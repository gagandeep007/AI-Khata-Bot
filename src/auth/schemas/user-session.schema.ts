/**
 * user-session.schema.ts
 * ----------------------
 * Stores server-side session tokens created after a successful TOTP verification.
 * Tokens expire after SESSION_TTL_DAYS and are deleted on sign-out.
 */

import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Document } from 'mongoose';

export type UserSessionDocument = UserSession & Document;

export const SESSION_TTL_DAYS = 30;

@Schema({ timestamps: true })
export class UserSession {
  /** The opaque session token sent to and stored by the browser. */
  @Prop({ required: true, unique: true, index: true })
  token: string;

  /** The phone number this session belongs to. */
  @Prop({ required: true, index: true })
  phoneNumber: string;

  /** Absolute expiry date — checked on every validate call. */
  @Prop({ required: true })
  expiresAt: Date;
}

export const UserSessionSchema = SchemaFactory.createForClass(UserSession);
