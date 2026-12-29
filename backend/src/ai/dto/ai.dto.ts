import { Type } from 'class-transformer';
import {
  ArrayMaxSize,
  IsArray,
  IsIn,
  IsInt,
  IsNotEmpty,
  IsOptional,
  IsString,
  MaxLength,
  Min,
  ValidateNested,
} from 'class-validator';
import { Bersihkan } from '../../common/utils/sanitize';
import { KATEGORI_MENU } from '../../menu/dto/create-menu.dto';
import { KATEGORI_USAHA } from '../../auth/dto/register.dto';

export class DeskripsiMenuDto {
  @Bersihkan()
  @IsString()
  @IsNotEmpty()
  @MaxLength(100)
  nama: string;

  @IsIn(KATEGORI_MENU)
  kategori: string;

  @IsOptional()
  @IsInt()
  @Min(0)
  harga?: number;

  @IsOptional()
  @Bersihkan()
  @IsString()
  @MaxLength(200)
  catatan?: string;
}

export class GenerateMenuDto {
  @Bersihkan()
  @IsString({ message: 'nama menu harus berupa teks' })
  @IsNotEmpty({ message: 'nama menu wajib diisi' })
  @MaxLength(100, { message: 'nama menu maksimal 100 karakter' })
  nama: string;

  @IsOptional()
  @Bersihkan()
  @IsString({ message: 'informasi tambahan harus berupa teks' })
  @MaxLength(500, { message: 'informasi tambahan maksimal 500 karakter' })
  informasi?: string;
}

export class RiwayatChatDto {
  @IsIn(['user', 'assistant'])
  role: 'user' | 'assistant';

  @Bersihkan()
  @IsString()
  @MaxLength(2000)
  content: string;
}

export class TanyaAsistenDto {
  @Bersihkan()
  @IsString()
  @IsNotEmpty()
  @MaxLength(500)
  pertanyaan: string;

  @IsOptional()
  @IsArray()
  @ArrayMaxSize(10)
  @ValidateNested({ each: true })
  @Type(() => RiwayatChatDto)
  riwayat?: RiwayatChatDto[];
}

export class TaglineWarungDto {
  @Bersihkan()
  @IsString()
  @IsNotEmpty()
  @MaxLength(100)
  namaWarung: string;

  @IsIn(KATEGORI_USAHA)
  kategoriUsaha: string;

  @IsOptional()
  @Bersihkan()
  @IsString()
  @MaxLength(200)
  alamat?: string;
}

export class DeskripsiMenuResponse {
  deskripsi: string;
}

export class GenerateMenuResponse {
  nama: string;
  kategori: string;
  deskripsi: string;
  harga: number;
}

export class InsightResponse {
  insight: string;
  dibuatPada: string;
  dariCache: boolean;
}

export class JawabanAsistenResponse {
  jawaban: string;
}

export class RekomendasiStokResponse {
  rekomendasi: string;
  dibuatPada: string;
}

export class TaglineWarungResponse {
  tagline: string;
}
