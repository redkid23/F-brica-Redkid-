# RedKid Shop: la tienda del chef

Tienda web lista en `tienda/index.html`, con catálogo, filtros, carrito en forma de comanda,
envío gratis desde $50 y formulario de "3 recetas gratis". Ahora está en **modo demo**:
todavía no cobra nada. Para venir de verdad faltan los pasos de abajo, que solo puedes hacer tú
(son tus cuentas y tu dinero).

## Qué vendemos y por qué (decisión en `ideas/decisiones.md`)
| Producto | Precio | Cómo se fabrica | Ganancia aprox. |
|---|---|---|---|
| Recetario RedKid viaja (PDF) | $9.99 | Lo hacemos nosotros, digital | ~$9.40 |
| Delantal del chef | $29.90 | Impresión bajo pedido | ~$10–12 |
| Gorro RK | $19.90 | Impresión bajo pedido | ~$6–8 |
| Tabla de cortar grabada | $34.90 | Impresión bajo pedido | ~$10–13 |
| Taza ¡Perfetto! | $16.90 | Impresión bajo pedido | ~$6–8 |
| Camiseta Secreto de cocina | $24.90 | Impresión bajo pedido | ~$9–11 |
| Imanes de comanda (4) | $9.90 | Impresión bajo pedido | ~$3–4 |

Las ganancias son **estimaciones** (precio menos costo típico de impresión bajo pedido y la comisión de Stripe).
Confírmalas con los precios reales del proveedor antes de lanzar.

**Impresión bajo pedido** (Printful o Printify): no compras stock. Cuando alguien paga, el proveedor
fabrica y envía el producto con tu marca. Cero inventario, cero riesgo de quedarte con cajas.

## Paso a paso para abrirla (≈ 1 tarde)
1. **Stripe** (gratis, cobra ~2,9% + 30¢ por venta): crea la cuenta en stripe.com. En *Payment Links*
   crea un enlace por producto y pégalo en el campo `pay` de cada producto en `index.html`.
   Al poner el primer enlace desaparece el aviso de modo demo.
   - Para que te paguen en tu banco, Stripe pide tus datos fiscales: eso lo haces tú.
2. **Printful o Printify** (gratis): sube el logo RK y el chef (`tienda/img/chef.png`; te puedo sacar versiones
   en alta resolución del motor), crea los 6 productos físicos y conecta los pedidos.
   Sin Shopify, los pedidos de Stripe se pasan al proveedor a mano o con Zapier.
   - **Más fácil todavía:** si prefieres no hacer eso a mano, usa **Shopify** (~$39/mes) y conecta Printful con un clic.
     Te paso los textos y productos de esta tienda tal cual.
3. **WhatsApp (opcional):** pon tu número en `CONFIG.whatsapp` y los carritos de varios productos se piden por WhatsApp.
4. **Publicarla gratis:** sube la carpeta `tienda/` a Netlify o Cloudflare Pages (arrastrar y soltar).
   Dominio propio (ej. redkidshop.com) ~ $12/año.
5. **Recetario:** el PDF lo hacemos con la fábrica a partir de las recetas de `recipes/`. Pídemelo y lo preparo.

## Cómo vender sin quemar dinero (no como en los reels)
- Empieza con **contenido orgánico**: cada video de RedKid termina con "el delantal del chef está en el link de la bio".
  Ya tienes 3 videos por semana: esa es la publicidad gratis.
- Si haces anuncios, empieza con **$5–10 al día**, 3–5 creativos (los hace la fábrica), y corta lo que en 3 días no vende.
- Apunta las ventas en `ideas/resultados.md`, igual que los videos.
- Nadie vende $12.000 en una noche empezando de cero. Meta realista del primer mes: las primeras 10–30 ventas.
