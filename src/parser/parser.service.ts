import { Injectable, Logger } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import OpenAI from 'openai';
import { FinancialMessageModel, FinancialMessageDocument } from './schemas/financial-message.schema';
import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';

@Injectable()
export class ParserService {
  private readonly logger = new Logger(ParserService.name);
  private openai: OpenAI;

  constructor(
    @InjectModel(FinancialMessageModel.name) private messageModel: Model<FinancialMessageDocument>
  ) {
    const openaiKey = process.env.OPEN_API_KEY || '';

    if (!openaiKey || openaiKey === 'your_openai_api_key_here') {
      this.logger.error('CRITICAL: OPEN_API_KEY is missing or invalid in .env. OpenAI integration will fail.');
    }
    
    this.openai = new OpenAI({ apiKey: openaiKey });
    this.logger.log('OpenAI Service Initialized (GPT-4o + Whisper)');
  }

  async getHistory(phoneNumber: string) {
    return this.messageModel.find({ phoneNumber }).sort({ createdAt: -1 }).exec();
  }

  async parseMessage(message: string, phoneNumber: string, file?: Express.Multer.File, audioFile?: Express.Multer.File): Promise<any> {
    const history = await this.messageModel.find({ phoneNumber }).sort({ createdAt: -1 }).limit(20).exec();
    const historyText = history.length > 0 
      ? `Recent History:\n${JSON.stringify(history.map(h => ({type: h.type, party: h.party, amount: h.amount, date: h.date, notes: h.notes})), null, 2)}`
      : `No recent history found.`;

    const systemPrompt = this.getSystemPrompt(historyText);

    try {
      let transcribedText = message || '';

      // Transcription with Whisper
      if (audioFile) {
        this.logger.log('Transcribing audio with OpenAI Whisper...');
        const tempPath = path.join(os.tmpdir(), `upload_${Date.now()}.wav`);
        fs.writeFileSync(tempPath, audioFile.buffer);
        
        try {
          const transcription = await this.openai.audio.transcriptions.create({
            file: fs.createReadStream(tempPath),
            model: 'whisper-1',
          });
          transcribedText = (transcribedText ? transcribedText + ' ' : '') + transcription.text;
          this.logger.log(`Whisper result: "${transcription.text}"`);
        } finally {
          if (fs.existsSync(tempPath)) fs.unlinkSync(tempPath);
        }
      }

      const messages: any[] = [{ role: 'system', content: systemPrompt }];
      let userContent: any[] = [];
      
      if (transcribedText) {
        userContent.push({ type: 'text', text: transcribedText });
      }

      if (file) {
        userContent.push({
          type: 'image_url',
          image_url: {
            url: `data:${file.mimetype};base64,${file.buffer.toString('base64')}`,
          },
        });
      }

      if (userContent.length === 0) {
        userContent.push({ type: 'text', text: '(Empty message)' });
      }

      messages.push({ role: 'user', content: userContent });

      const response = await this.openai.chat.completions.create({
        model: 'gpt-4o',
        messages,
        tools: [
          {
            type: 'function',
            function: {
              name: 'save_transaction',
              description: 'Record a new financial transaction into the database.',
              parameters: {
                type: 'object',
                properties: {
                  type: {
                    type: 'string',
                    enum: ['credit', 'debit', 'received', 'expense', 'borrowed', 'lent', 'income', 'returned', 'unknown'],
                    description: 'Type of transaction',
                  },
                  party: { type: 'string', description: 'Name involved' },
                  amount: { type: 'number', description: 'Amount' },
                  date: { type: 'string', description: 'YYYY-MM-DD' },
                  notes: { type: 'string', description: 'Summary' },
                  confidence: { type: 'number', description: '0.0 to 1.0' },
                },
                required: ['type', 'date', 'notes', 'confidence'],
              },
            },
          },
        ],
      });

      const responseMessage = response.choices[0].message;

      if (responseMessage.tool_calls && responseMessage.tool_calls.length > 0) {
        const toolCall = responseMessage.tool_calls[0];
        if (toolCall.function.name === 'save_transaction') {
          const args = JSON.parse(toolCall.function.arguments);
          const newTx = new this.messageModel({
            phoneNumber,
            ...args,
            party: args.party || null,
            amount: args.amount || null,
          });
          await newTx.save();
          return {
            type: 'record_transaction',
            data: newTx,
            tool_call: { name: toolCall.function.name, args }
          };
        }
      }

      return {
        type: 'query_answer',
        message: responseMessage.content,
      };

    } catch (error) {
      this.logger.error('OpenAI failed', error);
      return { type: 'error', message: `OpenAI error: ${error.message}` };
    }
  }

  private getSystemPrompt(historyText: string): string {
    return `You are an expert financial assistant for Indian shopkeepers. 
Parse transactions (credit, debit, received, expense, borrowed, lent, income, returned) accurately.
Handle Hindi, Punjabi, Hinglish, and English.

History:
${historyText}
`;
  }
}
