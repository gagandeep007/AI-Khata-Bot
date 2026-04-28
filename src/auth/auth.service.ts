/**
 * auth.service.ts
 * ---------------
 * Business logic for TOTP-based authentication and session management.
 *
 * TOTP Flow:
 *   1. setupAuth(phone)      → generates/retrieves TOTP secret, returns QR code URI.
 *   2. verifyToken(phone, token) → validates 6-digit TOTP code.
 *
 * Session Flow (called after successful TOTP):
 *   3. createSession(phone)  → mints a 30-day opaque token stored in MongoDB.
 *   4. validateSession(token) → checks the token is valid and not expired.
 *   5. deleteSession(token)  → invalidates the token on sign-out.
 */

import { Injectable, Logger } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { randomBytes } from 'crypto';
import { authenticator } from 'otplib';
import * as QRCode from 'qrcode';
import { UserAuth, UserAuthDocument } from './schemas/user-auth.schema';
import { UserSession, UserSessionDocument, SESSION_TTL_DAYS } from './schemas/user-session.schema';

@Injectable()
export class AuthService {
  private readonly logger = new Logger(AuthService.name);
  private readonly APP_NAME = 'Bahi-Khata AI';

  constructor(
    @InjectModel(UserAuth.name)
    private readonly userAuthModel: Model<UserAuthDocument>,

    @InjectModel(UserSession.name)
    private readonly userSessionModel: Model<UserSessionDocument>,
  ) {}

  // ── TOTP ──────────────────────────────────────────────────────────────────

  /**
   * Generate (or reuse) a TOTP secret for the given phone number.
   * Returns the otpauth URI and a QR-code data-URL for the front-end.
   */
  async setupAuth(phoneNumber: string): Promise<{
    secret: string;
    otpauthUrl: string;
    qrCodeDataUrl: string;
    isNewUser: boolean;
  }> {
    let record = await this.userAuthModel.findOne({ phoneNumber }).exec();
    const isNewUser = !record;

    if (!record) {
      const secret = authenticator.generateSecret();
      record = new this.userAuthModel({ phoneNumber, totpSecret: secret });
      await record.save();
      this.logger.log(`New TOTP secret generated for ${phoneNumber}`);
    }

    const otpauthUrl = authenticator.keyuri(phoneNumber, this.APP_NAME, record.totpSecret);
    const qrCodeDataUrl = await QRCode.toDataURL(otpauthUrl);

    return { secret: record.totpSecret, otpauthUrl, qrCodeDataUrl, isNewUser };
  }

  /**
   * Verify a TOTP token. Marks the user as verified on first success.
   * otplib uses a ±1 step (30 s) window to tolerate clock skew.
   */
  async verifyToken(
    phoneNumber: string,
    token: string,
  ): Promise<{ success: boolean; message: string }> {
    const record = await this.userAuthModel.findOne({ phoneNumber }).exec();

    if (!record) {
      return { success: false, message: 'Phone number not registered. Please set up first.' };
    }

    const isValid = authenticator.verify({ token, secret: record.totpSecret });

    if (isValid && !record.isVerified) {
      record.isVerified = true;
      await record.save();
    }

    return {
      success: isValid,
      message: isValid ? 'Verified successfully.' : 'Invalid or expired code. Try again.',
    };
  }

  // ── Session ────────────────────────────────────────────────────────────────

  /**
   * Create a new 30-day session token for the given phone number.
   * Called immediately after a successful TOTP verification.
   */
  async createSession(phoneNumber: string): Promise<{
    token: string;
    expiresAt: Date;
  }> {
    const token = randomBytes(32).toString('hex'); // 64-char hex string
    const expiresAt = new Date();
    expiresAt.setDate(expiresAt.getDate() + SESSION_TTL_DAYS);

    await this.userSessionModel.create({ token, phoneNumber, expiresAt });
    this.logger.log(`Session created for ${phoneNumber}, expires ${expiresAt.toISOString()}`);

    return { token, expiresAt };
  }

  /**
   * Validate a session token.
   * Returns the phone number on success, or null if invalid / expired.
   */
  async validateSession(
    token: string,
  ): Promise<{ valid: boolean; phoneNumber: string | null }> {
    const session = await this.userSessionModel.findOne({ token }).exec();

    if (!session) {
      return { valid: false, phoneNumber: null };
    }

    if (session.expiresAt < new Date()) {
      await session.deleteOne();
      return { valid: false, phoneNumber: null };
    }

    return { valid: true, phoneNumber: session.phoneNumber };
  }

  /**
   * Delete a session token (sign-out). Silent if the token doesn't exist.
   */
  async deleteSession(token: string): Promise<void> {
    await this.userSessionModel.deleteOne({ token }).exec();
    this.logger.log(`Session ${token.substring(0, 8)}… deleted`);
  }
}
