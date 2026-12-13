// Identidad por país: colores de las letras (bandera) y la ropa del chef según la cocina de la receta.
// a = color principal de texto, b = segundo color, c = acento; bandera = franjas para chips y etiquetas.
export const PAISES = {
  MX: { nombre: 'México', a: '#22a55b', b: '#ffffff', c: '#e2312d', bandera: ['#006847', '#ffffff', '#ce1126'],
        ropa: { estilo: 'taquero', chaqueta: '#f4f2ec', vivo: '#006847', vivo2: '#ce1126', delantal: 'sarape', cabeza: 'paliacate', paliacate: '#c8221d' },
        mesa: '¡Mesa cuatro, buen provecho!', letrero: 'TAQUERÍA' },
  IT: { nombre: 'Italia', a: '#22a55b', b: '#ffffff', c: '#e2312d', bandera: ['#009246', '#ffffff', '#ce2b37'],
        ropa: { estilo: 'chef', chaqueta: '#f7f6f2', vivo: '#009246', vivo2: '#ce2b37', delantal: 'blanco', cabeza: 'toque', panuelo: true },
        mesa: '¡Buon appetito!', letrero: 'TRATTORIA' },
  VE: { nombre: 'Venezuela', a: '#ffcc00', b: '#3b7bff', c: '#e2312d', bandera: ['#ffcc00', '#00247d', '#cf142b'],
        ropa: { estilo: 'arepera', chaqueta: '#f4f2ec', vivo: '#00247d', vivo2: '#cf142b', delantal: 'tricolor', cabeza: 'gorra' },
        mesa: '¡Buen provecho, mi pana!', letrero: 'AREPERA' },
};
export const pais = o => PAISES[o.pais] || PAISES.MX;
