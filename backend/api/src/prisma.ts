import { Injectable, OnModuleDestroy } from "@nestjs/common";
import { PrismaClient } from "@prisma/client";
@Injectable()
export class PrismaService extends PrismaClient implements OnModuleDestroy {
  constructor() {
    super();
    return this.$extends({
      query: {
        async $allOperations({ model, operation, args, query }) {
            const start = Date.now();
            try {
              const result = await query(args);
              console.log(JSON.stringify({ event: "database.operation", model, operation, success: true, duration_ms: Date.now() - start }));
              return result;
            } catch (error) {
              console.error(JSON.stringify({ event: "database.operation", model, operation, success: false, duration_ms: Date.now() - start }));
              throw error;
            }
        },
      },
    }) as unknown as this;
  }
  async onModuleDestroy() {
    await this.$disconnect();
  }
}
