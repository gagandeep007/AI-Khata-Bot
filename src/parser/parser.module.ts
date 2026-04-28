import { Module } from '@nestjs/common';
import { MongooseModule } from '@nestjs/mongoose';
import { ParserService } from './parser.service';
import { ParserController } from './parser.controller';
import { FinancialMessageModel, FinancialMessageSchema } from './schemas/financial-message.schema';

@Module({
  imports: [
    MongooseModule.forFeature([
      { name: FinancialMessageModel.name, schema: FinancialMessageSchema },
    ]),
  ],
  controllers: [ParserController],
  providers: [ParserService],
})
export class ParserModule {}
