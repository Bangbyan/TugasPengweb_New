import { Logger } from '@nestjs/common';
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { konfigurasiApp, pasangSwagger } from './app.setup';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);  

  konfigurasiApp(app);
  pasangSwagger(app);
  app.enableShutdownHooks();

  const port = process.env.PORT ?? 3000;
  await app.listen(port, '0.0.0.0');
  Logger.log(
    `Warung UMKM API berjalan di port ${port} (dokumentasi: /docs)`,
    'Bootstrap',
  );
}

void bootstrap();