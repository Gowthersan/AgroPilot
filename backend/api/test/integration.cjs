require('dotenv').config({path:'../.env'});
const {PrismaClient}=require('@prisma/client');
const {S3Client,DeleteObjectCommand}=require('@aws-sdk/client-s3');
const assert=require('node:assert/strict');
const {randomUUID}=require('crypto');
const db=new PrismaClient();
const storage=new S3Client({endpoint:process.env.AWS_ENDPOINT_URL_S3,region:process.env.AWS_REGION,forcePathStyle:true});
const base=process.env.TEST_API_BASE_URL || 'http://127.0.0.1:3001/api/v1';
const users=[];
async function request(path, options={}) {const r=await fetch(base+path,options); const body=await r.json(); return {r,body};}
async function run() {
 const email=`api-test-${randomUUID()}@example.test`;
 const a=await request('/auth/register',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({full_name:'Test User',email,password:'correct-horse-battery'})});
 assert.equal(a.r.status,201,JSON.stringify(a.body)); users.push(a.body.user.id); assert.equal(a.body.user.role,'farmer');
 const token=a.body.access_token; const headers={authorization:`Bearer ${token}`,'content-type':'application/json'};
 const bad=await request('/auth/login',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({email,password:'wrong'})}); assert.equal(bad.r.status,401);
 const defaults=await Promise.all([request('/crops/model-defaults',{method:'POST',headers}),request('/crops/model-defaults',{method:'POST',headers})]); assert.equal(defaults[0].r.status,200,JSON.stringify(defaults[0].body)); assert.deepEqual(defaults[0].body.items.map(x=>x.id),defaults[1].body.items.map(x=>x.id));
 const crop=await request('/crops',{method:'POST',headers,body:JSON.stringify({model_signal:'manioc',plot_name:'Integration plot'})}); assert.equal(crop.r.status,201,JSON.stringify(crop.body));
 const other=await request('/auth/register',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({full_name:'Test Other',email:`api-test-${randomUUID()}@example.test`,password:'correct-horse-battery'})}); assert.equal(other.r.status,201); users.push(other.body.user.id);
 const blocked=await request(`/crops/${crop.body.id}`,{method:'PATCH',headers:{authorization:`Bearer ${other.body.access_token}`,'content-type':'application/json'},body:JSON.stringify({name:'Other'})}); assert.equal(blocked.r.status,404);
 const png=require('node:fs').readFileSync('test/blue.png');
 const form=new FormData(); form.append('file',new Blob([png],{type:'image/png'}),'test.png'); form.append('crop_id',crop.body.id);
 const analysis=await request('/diagnosis/analyze',{method:'POST',headers:{authorization:`Bearer ${token}`},body:form}); assert.equal(analysis.r.status,200,JSON.stringify(analysis.body)); assert.equal(analysis.body.model.is_fallback,false);
 const id=analysis.body.diagnosis_id;
 const history=await request('/diagnosis/history',{headers}); assert.equal(history.r.status,200); assert.equal(history.body.items.length,1);
 const signedImageUrl = new URL(history.body.items[0].image_urls[0]);
 const image = await fetch(signedImageUrl);
 assert.equal(image.status, 200);
 assert.deepEqual(Buffer.from(await image.arrayBuffer()), png);
 const unsignedImageUrl = new URL(signedImageUrl);
 unsignedImageUrl.search = '';
 assert.ok([401, 403, 404].includes((await fetch(unsignedImageUrl)).status));
 const publicUpload = await fetch(new URL('/uploads/example.jpg', base));
 assert.equal(publicUpload.status, 404);
 const feedback=await request(`/diagnosis/${id}/feedback`,{method:'POST',headers,body:JSON.stringify({validation:'confirmed'})}); assert.equal(feedback.r.status,201);
 const forbid=await request(`/diagnosis/${id}`,{headers:{authorization:`Bearer ${other.body.access_token}`}}); assert.equal(forbid.r.status,404);
 const otherHeaders = { authorization: `Bearer ${other.body.access_token}` };
 const otherHistory = await request('/diagnosis/history', { headers: otherHeaders });
 assert.equal(otherHistory.r.status, 200);
 assert.equal(otherHistory.body.total, 0);
 const anonymous = await request(`/diagnosis/${id}`);
 assert.equal(anonymous.r.status, 401);

 const analysisHeaders = { authorization: `Bearer ${token}` };
 const unsupportedForm = new FormData();
 unsupportedForm.append('file', new Blob([png], { type: 'image/png' }), 'test.png');
 unsupportedForm.append('crop', 'patate douce');
 const unsupported = await request('/diagnosis/analyze', {
   method: 'POST',
   headers: analysisHeaders,
   body: unsupportedForm,
 });
 assert.equal(unsupported.r.status, 422);
 assert.equal(unsupported.body.code, 'unsupported_crop');
 for (let attempt = 0; attempt < 3; attempt++) {
   const invalid = await request('/diagnosis/analyze', { method: 'POST', headers: analysisHeaders });
   assert.equal(invalid.r.status, 400);
 }
 const limited = await request('/diagnosis/analyze', { method: 'POST', headers: analysisHeaders });
 assert.equal(limited.r.status, 429);
 assert.equal(limited.body.code, 'analysis_rate_limited');
 assert.ok(Number(limited.r.headers.get('retry-after')) > 0);
 const otherAttempt = await request('/diagnosis/analyze', { method: 'POST', headers: otherHeaders });
 assert.equal(otherAttempt.r.status, 400);
 const admin=await request('/admin/export-training-data',{headers}); assert.equal(admin.r.status,403);
 const saved=await db.diagnosis.findUniqueOrThrow({where:{id}});
 assert.deepEqual(saved.model_raw_output,analysis.body.model.raw_output);
 assert.ok(Object.keys(saved.model_raw_output).length > 0);
 const reviewerHeaders={...otherHeaders,'content-type':'application/json'};
 const consent=(requestHeaders,value)=>request(`/diagnosis/${id}/training-consent`,{
   method:'PATCH',headers:requestHeaders,body:JSON.stringify({consent_training:value,notice_version:'integration-v1'}),
 });
 const review=(requestHeaders,label)=>request(`/admin/diagnosis/${id}/training-review`,{
   method:'PATCH',headers:requestHeaders,body:JSON.stringify({label_final:label}),
 });
 assert.equal((await consent(reviewerHeaders,true)).r.status,404);
 assert.equal((await review(headers,'healthy')).r.status,403);
 await db.user.update({where:{id:other.body.user.id},data:{role:'technician'}});
 assert.equal((await review(reviewerHeaders,'healthy')).r.status,404);
 assert.equal((await consent(headers,true)).r.status,200);
 const reviewImage=await request(`/admin/diagnosis/${id}/training-review`,{headers:reviewerHeaders});
 assert.equal(reviewImage.r.status,200);
 assert.equal((await fetch(reviewImage.body.image_url)).status,200);
 assert.equal((await review(reviewerHeaders,'invalid-label')).r.status,400);
 assert.equal((await review(reviewerHeaders,'healthy')).r.status,200);
 await db.user.update({where:{id:other.body.user.id},data:{role:'admin'}});
 const trainingExport=(after='')=>request('/admin/export-training-data'+(after ? '?after='+encodeURIComponent(after) : ''),{headers:reviewerHeaders});
 const exported=(await trainingExport()).body.items.find(item=>item.diagnosis_id===id);
 assert.equal(exported.label_final,'healthy');
 assert.equal(exported.plot_name,'Integration plot');
 assert.equal((await fetch(exported.image_url)).status,200);
 assert.equal((await trainingExport(id)).body.items.some(item=>item.diagnosis_id===id),false);
 assert.equal((await consent(headers,false)).r.status,200);
 assert.equal((await trainingExport()).body.items.some(item=>item.diagnosis_id===id),false);
 await storage.send(new DeleteObjectCommand({Bucket:process.env.NEON_STORAGE_BUCKET || 'agropilot',Key:saved.image_key}));
 assert.ok([403,404].includes((await fetch(signedImageUrl)).status));
 const refreshed=await request('/auth/refresh',{method:'POST',headers}); assert.equal(refreshed.r.status,200); assert.equal((await request('/auth/me',{headers})).r.status,401);
 assert.equal((await request('/auth/me',{headers:{authorization:`Bearer ${refreshed.body.access_token}`}})).r.status,200);
 console.log('PASS real inference, rate limiting, authorization, consent withdrawal, review, export, image deletion and session rotation');
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{for(const id of users){const images=await db.diagnosis.findMany({where:{user_id:id},select:{image_key:true}}); for(const image of images) await storage.send(new DeleteObjectCommand({Bucket:process.env.NEON_STORAGE_BUCKET || 'agropilot',Key:image.image_key})); await db.user.deleteMany({where:{id}});} await db.$disconnect();});
