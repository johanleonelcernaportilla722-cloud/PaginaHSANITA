// ============================================================
//  TEMA DE FIESTAS (luces, saludo y barra de aviso)
//  Se enciende solo del 1 de diciembre al 6 de enero, hora de Perú, y se apaga solo.
//  Para verlo en otra fecha, agrega ?fiestas=navidad al final de la dirección
//  (también sirve ?fiestas=anonuevo o ?fiestas=verano).
//  Para apagarlo del todo, cambia "activo" a false.
// ============================================================
export const fiestas = {
  activo: true,
  fases: [
    {
      id: "navidad", // 1 al 25 de diciembre
      saludo: "Feliz Navidad desde Barranca",
      barra: "¿Vienes por las fiestas? Consulta tu habitación.",
      wa: "Hola, vi la web y quiero consultar una habitación para las fiestas en Hostal Anita.",
    },
    {
      id: "anonuevo", // 26 al 31 de diciembre
      saludo: "Recibe el Año Nuevo en Barranca",
      barra: "Consulta tu habitación para fin de año.",
      wa: "Hola, vi la web y quiero consultar una habitación para Año Nuevo en Hostal Anita.",
    },
    {
      id: "verano", // 1 al 6 de enero
      saludo: "Feliz Año Nuevo desde Barranca",
      barra: "Estamos en temporada de playa. Consulta tu habitación.",
      wa: "Hola, vi la web y quiero consultar una habitación para este verano en Hostal Anita.",
    },
  ],
};

export const coloresLuces = ["#d23b3b", "#f2b632", "#2c8a57", "#2f8f93"];
