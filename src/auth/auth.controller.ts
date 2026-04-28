/**
 * auth.controller.ts
 * ------------------
 * HTTP endpoints for TOTP-based authentication and session management.
 *
 * POST /auth/setup              – initialise TOTP for a phone number.
 * POST /auth/verify             – verify a TOTP code.
 * POST /auth/session/create     – mint a persistent session token (call after verify).
 * POST /auth/session/validate   – validate a session token on page load.
 * POST /auth/session/delete     – invalidate a session token on sign-out.
 */

import { Controller, Post, Body, BadRequestException } from '@nestjs/common';
import { AuthService } from './auth.service';

class SetupAuthDto {
  phoneNumber: string;
}

class VerifyAuthDto {
  phoneNumber: string;
  token: string;
}

class CreateSessionDto {
  phoneNumber: string;
}

class ValidateSessionDto {
  token: string;
}

class DeleteSessionDto {
  token: string;
}

@Controller('auth')
export class AuthController {
  constructor(private readonly authService: AuthService) {}

  // ── TOTP ──────────────────────────────────────────────────────────────────

  /** Returns a TOTP secret and QR-code data-URL to display in the front-end. */
  @Post('setup')
  async setup(@Body() body: SetupAuthDto) {
    if (!body.phoneNumber) throw new BadRequestException('phoneNumber is required');
    return this.authService.setupAuth(body.phoneNumber);
  }

  /** Validates a 6-digit TOTP code. Returns { success, message }. */
  @Post('verify')
  async verify(@Body() body: VerifyAuthDto) {
    if (!body.phoneNumber || !body.token) {
      throw new BadRequestException('phoneNumber and token are required');
    }
    return this.authService.verifyToken(body.phoneNumber, body.token);
  }

  // ── Session ────────────────────────────────────────────────────────────────

  /** Mint a 30-day session token after successful TOTP. Returns { token, expiresAt }. */
  @Post('session/create')
  async createSession(@Body() body: CreateSessionDto) {
    if (!body.phoneNumber) throw new BadRequestException('phoneNumber is required');
    return this.authService.createSession(body.phoneNumber);
  }

  /** Validate a browser-stored token on page load. Returns { valid, phoneNumber }. */
  @Post('session/validate')
  async validateSession(@Body() body: ValidateSessionDto) {
    if (!body.token) throw new BadRequestException('token is required');
    return this.authService.validateSession(body.token);
  }

  /** Invalidate a session token on sign-out. */
  @Post('session/delete')
  async deleteSession(@Body() body: DeleteSessionDto) {
    if (!body.token) throw new BadRequestException('token is required');
    await this.authService.deleteSession(body.token);
    return { success: true };
  }
}
