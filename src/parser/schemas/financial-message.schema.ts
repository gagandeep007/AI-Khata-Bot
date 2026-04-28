import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Document } from 'mongoose';

export type FinancialMessageDocument = FinancialMessageModel & Document;

@Schema({ timestamps: true })
export class FinancialMessageModel {
  @Prop({ required: true, index: true })
  phoneNumber: string;

  @Prop({ required: true, enum: ['credit', 'debit', 'received', 'expense', 'borrowed', 'lent', 'income', 'returned', 'unknown'] })
  type: string;

  @Prop()
  party: string;

  @Prop()
  amount: number;

  @Prop()
  date: string;

  @Prop()
  notes: string;

  @Prop()
  confidence: number;
}

export const FinancialMessageSchema = SchemaFactory.createForClass(FinancialMessageModel);
