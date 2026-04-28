import { Controller, Post, Body, UseInterceptors, UploadedFiles, BadRequestException, Get, Param } from '@nestjs/common';
import { AnyFilesInterceptor } from '@nestjs/platform-express';
import { ParserService } from './parser.service';

@Controller('webhook')
export class ParserController {
  constructor(private readonly parserService: ParserService) {}

  @Post('whatsapp')
  @UseInterceptors(AnyFilesInterceptor())
  async handleWhatsappMessage(
    @Body('message') message: string,
    @Body('phoneNumber') phoneNumber: string,
    @UploadedFiles() files?: Array<Express.Multer.File>
  ): Promise<any> {
    if (!phoneNumber) {
      throw new BadRequestException('phoneNumber is required');
    }
    const messageText = message || '';
    const imageFile = files?.find(f => f.fieldname === 'file');
    const audioFile = files?.find(f => f.fieldname === 'audio');
    
    return this.parserService.parseMessage(messageText, phoneNumber, imageFile, audioFile);
  }

  @Get('transactions/:phoneNumber')
  async getTransactions(@Param('phoneNumber') phoneNumber: string) {
    return this.parserService.getHistory(phoneNumber);
  }
}
