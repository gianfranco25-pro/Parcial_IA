# 📁 Guía de Assets - Frontend

## 🖼️ Dónde Poner tus Archivos

### Iconos (SVG, PNG)
```
📂 src/assets/icons/
   ├── logo.svg
   ├── menu.svg
   ├── user.svg
   ├── cart.svg
   ├── settings.svg
   └── ...
```

**Usar en el código:**
```jsx
import logoIcon from '@/assets/icons/logo.svg';

<img src={logoIcon} alt="Logo" />
```

### Imágenes (PNG, JPG, WebP)
```
📂 src/assets/images/
   ├── hero-banner.jpg
   ├── product-placeholder.png
   ├── avatar-default.png
   └── ...
```

**Usar en el código:**
```jsx
import heroImage from '@/assets/images/hero-banner.jpg';

<img src={heroImage} alt="Hero" />
```

### Archivos Públicos (acceso directo por URL)
```
📂 public/
   ├── icons/
   │   ├── favicon.ico
   │   ├── apple-touch-icon.png
   │   └── android-chrome.png
   └── images/
       ├── logo-full.png
       └── og-image.jpg
```

**Usar en el código:**
```jsx
<img src="/icons/logo-full.png" alt="Logo" />
```

## 📝 Convenciones de Nombres

### Iconos
- `icon-name.svg` - Minúsculas con guiones
- Ejemplos: `user-icon.svg`, `menu-icon.svg`, `close-icon.svg`

### Imágenes
- `image-name.png` - Minúsculas con guiones
- Ejemplos: `hero-banner.jpg`, `product-placeholder.png`

## 🎨 Formatos Recomendados

### Para Iconos:
- ✅ **SVG** (preferido - escalable y ligero)
- ✅ PNG transparente (24x24, 32x32, 48x48)

### Para Imágenes:
- ✅ **WebP** (mejor compresión)
- ✅ PNG (transparencias)
- ✅ JPG (fotos)

## 📊 Datos CSV/JSON

Si tienes datos en CSV para poblar el sistema:

```
📂 src/data/
   ├── products.json
   ├── categories.json
   └── mock-data.json
```

**Ejemplo de uso:**
```jsx
import productsData from '@/data/products.json';

const products = productsData.map(item => ({
  id: item.id,
  name: item.name,
  // ...
}));
```

## 🚀 Proceso de Trabajo

1. **Exporta desde Figma:**
   - Iconos → SVG
   - Imágenes → PNG/JPG (2x para retina)

2. **Coloca los archivos:**
   - Iconos → `src/assets/icons/`
   - Imágenes → `src/assets/images/`
   - Favicon, etc → `public/icons/`

3. **Avísame:**
   - "Subí los iconos en `src/assets/icons/`"
   - "Las imágenes están en `src/assets/images/`"
   - Y yo las integro en los componentes

## 💡 Tips

- Nombres descriptivos en inglés
- Optimiza las imágenes antes de subirlas (TinyPNG, SVGOMR)
- SVG sin dimensiones fijas para poder escalar
- Iconos en negro (#000000) para poder cambiar color con CSS

## 📱 Ejemplos de Uso

### Logo
```jsx
import logo from '@/assets/icons/logo.svg';

<img src={logo} className="h-8 w-auto" alt="ClothingAI" />
```

### Ícono con Tailwind
```jsx
<img 
  src="/icons/user.svg" 
  className="w-6 h-6 text-blue-500"
  alt="Usuario" 
/>
```

### Imagen de fondo
```jsx
<div 
  className="bg-cover bg-center h-64"
  style={{ backgroundImage: `url(${heroImage})` }}
>
  Contenido
</div>
```

---

**¿Tienes los archivos listos?** Solo dime dónde los pusiste y los integro en el frontend 🎨
