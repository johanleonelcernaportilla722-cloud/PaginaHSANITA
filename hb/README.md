# Web del hostal en Barranca (Astro)

## Cómo usarlo
1. `npm install`
2. `npm run dev` → abre http://localhost:4321
3. Edita **src/data/hostal.ts** (nombre, WhatsApp, precios, dirección, redes).
4. Copia las fotos de los cuartos en `src/fotos/matrimonial/` y `src/fotos/familiar/` (1.jpg, 2.jpg...). La web las reduce y las muestra sola en la página de cada habitación.
5. `npm run build` genera la carpeta `dist/` lista para subir.

## Publicar
Igual que itsoluciones.biz: sitio estático. Sube `dist/` a Netlify, Vercel, Cloudflare Pages o tu hosting.
Cambia `site` en astro.config.mjs por tu dominio.

## Tema de fiestas
- Se enciende solo del 1 de diciembre al 6 de enero. Textos y apagado: `src/data/fiestas.ts`.
- Para verlo en otra fecha: agrega `?fiestas=navidad`, `?fiestas=anonuevo` o `?fiestas=verano` a la dirección.

## Datos que faltan en src/data/hostal.ts
Correo, enlace de reseñas de Google, Facebook, Instagram, TikTok y Libro de Reclamaciones.
Mientras estén vacíos (""), la web no los muestra. Los precios deben ser iguales a los de la hoja de Google.
