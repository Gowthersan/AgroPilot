const {PrismaClient}=require('@prisma/client');
const {S3Client,DeleteObjectCommand}=require('@aws-sdk/client-s3');
const assert=require('node:assert/strict');
const {randomUUID}=require('crypto');
for (const variable of ['DATABASE_URL','TEST_API_BASE_URL','AWS_ENDPOINT_URL_S3']) {
  assert.ok(process.env[variable], `Set ${variable} for the isolated integration stack`);
}
const db=new PrismaClient();
const storage=new S3Client({endpoint:process.env.AWS_ENDPOINT_URL_S3,region:process.env.AWS_REGION,forcePathStyle:true});
const base=process.env.TEST_API_BASE_URL;
const useMock=process.env.TEST_USE_MOCK_INFERENCE==='1';
const users=[];
async function request(path, options={}) {const r=await fetch(base+path,options); const body=await r.json(); return {r,body};}

async function analyze(png, token, fields) {
  const body=new FormData();
  body.append('file',new Blob([png],{type:'image/png'}),'test.png');
  for (const [name,value] of Object.entries(fields)) body.append(name,value);
  const result=await request('/diagnosis/analyze',{method:'POST',headers:{authorization:`Bearer ${token}`},body});
  assert.equal(result.r.status,200,JSON.stringify(result.body));
  assert.equal(result.body.model.is_fallback,useMock);
  return result.body;
}

async function verifyStoredDiagnosis(analysis, crop, plotName) {
  const saved=await db.diagnosis.findUniqueOrThrow({where:{id:analysis.diagnosis_id}});
  assert.equal(saved.normalized_crop,crop);
  assert.equal(saved.plot_name,plotName);
  assert.equal(saved.consent_training,false);
  assert.equal(saved.consent_training_recorded_at,null);
  assert.equal(saved.label_final,null);
  assert.deepEqual(saved.model_raw_output,analysis.model.raw_output);
  if (useMock) {
    assert.equal(saved.model_raw_output.source,'deterministic_hash_mock');
    assert.equal(saved.model_raw_output.artifact,undefined);
  } else {
    assert.ok(saved.model_raw_output.artifact.version);
    assert.match(saved.model_raw_output.artifact.artifact_sha256,/^[a-f0-9]{64}$/);
  }
  return saved;
}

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
 const analysis=await analyze(png,token,{crop_id:crop.body.id});
 const id=analysis.diagnosis_id;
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

 const maize=await analyze(png,token,{crop:'maize',plot_name:'Integration maize plot'});
 const maizeId=maize.diagnosis_id;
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
 for (let attempt = 0; attempt < 2; attempt++) {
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
 const saved=await verifyStoredDiagnosis(analysis,'manioc','Integration plot');
 const savedMaize=await verifyStoredDiagnosis(maize,'maïs','Integration maize plot');
 const reviewerHeaders={...otherHeaders,'content-type':'application/json'};
 const consent=(requestHeaders,value,diagnosisId=id)=>request(`/diagnosis/${diagnosisId}/training-consent`,{
   method:'PATCH',headers:requestHeaders,body:JSON.stringify({consent_training:value,notice_version:'integration-v1'}),
 });
 const review=(requestHeaders,label,diagnosisId=id)=>request(`/admin/diagnosis/${diagnosisId}/training-review`,{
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
 assert.equal((await consent(headers,true,maizeId)).r.status,200);
 assert.equal((await review(reviewerHeaders,'mosaic',maizeId)).r.status,400);
 assert.equal((await review(reviewerHeaders,'common_rust',maizeId)).r.status,200);
 const reviewedMaize=await db.diagnosis.findUniqueOrThrow({where:{id:maizeId}});
 assert.equal(reviewedMaize.consent_training,true);
 assert.equal(reviewedMaize.consent_training_version,'integration-v1');
 assert.ok(reviewedMaize.consent_training_recorded_at instanceof Date);
 assert.equal(reviewedMaize.reviewed_by,other.body.user.id);
 assert.ok(reviewedMaize.reviewed_at instanceof Date);
 await db.user.update({where:{id:other.body.user.id},data:{role:'admin'}});
 const trainingExport=(after='')=>request('/admin/export-training-data'+(after ? '?after='+encodeURIComponent(after) : ''),{headers:reviewerHeaders});
 const {r:exportResponse,body:exportBody}=await trainingExport();
 assert.equal(exportResponse.status,200);
 const exported=exportBody.items.find(item=>item.diagnosis_id===id);
 assert.equal(exported.label_final,'healthy');
 assert.equal(exported.plot_name,'Integration plot');
 assert.equal((await fetch(exported.image_url)).status,200);
 const exportedMaize=exportBody.items.find(item=>item.diagnosis_id===maizeId);
 assert.equal(exportedMaize.crop,'maïs');
 assert.equal(exportedMaize.plot_name,'Integration maize plot');
 assert.equal(exportedMaize.label_final,'common_rust');
 assert.deepEqual(exportedMaize.model_raw_output,savedMaize.model_raw_output);
 const maizePhoto=await fetch(exportedMaize.image_url);
 assert.equal(maizePhoto.status,200);
 assert.deepEqual(Buffer.from(await maizePhoto.arrayBuffer()),png);
 assert.equal((await trainingExport(id)).body.items.some(item=>item.diagnosis_id===id),false);
 assert.equal((await consent(headers,false)).r.status,200);
 const afterWithdrawal=(await trainingExport()).body.items;
 assert.equal(afterWithdrawal.some(item=>item.diagnosis_id===id),false);
 assert.equal(afterWithdrawal.some(item=>item.diagnosis_id===maizeId),true);
 const withdrawn=await db.diagnosis.findUniqueOrThrow({where:{id}});
 assert.equal(withdrawn.consent_training,false);
 assert.deepEqual(withdrawn.model_raw_output,saved.model_raw_output);
 await storage.send(new DeleteObjectCommand({Bucket:process.env.NEON_STORAGE_BUCKET || 'agropilot',Key:saved.image_key}));
 assert.ok([403,404].includes((await fetch(signedImageUrl)).status));
 const refreshed=await request('/auth/refresh',{method:'POST',headers}); assert.equal(refreshed.r.status,200); assert.equal((await request('/auth/me',{headers})).r.status,401);
 assert.equal((await request('/auth/me',{headers:{authorization:`Bearer ${refreshed.body.access_token}`}})).r.status,200);
 console.log(`PASS ${useMock ? 'test fallback' : 'real inference'}, cassava and maize storage, rate limiting, authorization, consent withdrawal, review, export, image deletion and session rotation`);
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{for(const id of users){const images=await db.diagnosis.findMany({where:{user_id:id},select:{image_key:true}}); for(const image of images) await storage.send(new DeleteObjectCommand({Bucket:process.env.NEON_STORAGE_BUCKET || 'agropilot',Key:image.image_key})); await db.user.deleteMany({where:{id}});} await db.$disconnect();});
