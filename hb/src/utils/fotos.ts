import type { ImageMetadata } from "astro";

// Fotos de las habitaciones: basta con copiarlas en src/fotos/matrimonial/ o src/fotos/familiar/.
// La web las encuentra sola, las reduce y las muestra en orden de nombre (1.jpg, 2.jpg...).
const todas = import.meta.glob<{ default: ImageMetadata }>("../fotos/**/*.{jpg,jpeg,png,webp,JPG,JPEG,PNG,WEBP}", { eager: true });

export const fotosDe = (tipo: string) =>
  Object.entries(todas)
    .filter(([ruta]) => ruta.includes(`/fotos/${tipo}/`))
    .sort(([a], [b]) => a.localeCompare(b, "es", { numeric: true }))
    .map(([, m]) => m.default);
