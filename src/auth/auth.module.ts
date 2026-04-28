/**
 * auth.module.ts
 * --------------
 * NestJS module wiring for the authentication feature.
 * Registers both Mongoose models and exports AuthService.
 */

import { Module } from '@nestjs/common';
import { MongooseModule } from '@nestjs/mongoose';
import { AuthController } from './auth.controller';
import { AuthService } from './auth.service';
import { UserAuth, UserAuthSchema } from './schemas/user-auth.schema';
import { UserSession, UserSessionSchema } from './schemas/user-session.schema';

@Module({
  imports: [
    MongooseModule.forFeature([
      { name: UserAuth.name,    schema: UserAuthSchema    },
      { name: UserSession.name, schema: UserSessionSchema },
    ]),
  ],
  controllers: [AuthController],
  providers: [AuthService],
  exports: [AuthService],
})
export class AuthModule {}
