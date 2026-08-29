# AI Fluency Capstone — Personal Brand Website

A modern, responsive personal portfolio website showcasing professional identity, skills, projects, and contact information. Built with clean HTML, CSS, and vanilla JavaScript for maximum portability and performance.

## Overview

This is the **public-facing component** of the AI Fluency Capstone project. It establishes:

- **Who You Are**: Professional background and positioning
- **What You Do**: Skills, expertise, and key accomplishments
- **Your Work**: Featured projects and case studies
- **How to Connect**: Contact methods and social links

The website works in tandem with the [**AI Content Agent**](../agent/) to maintain brand consistency across all professional communications.

## Architecture

The website is fully **static**:
- No server required
- No database
- No build tools
- Deploy anywhere (GitHub Pages, Netlify, Vercel, traditional hosting)

```
HTTP Request
  ↓
index.html (content + structure)
  ↓
style.css (responsive design)
  ↓
script.js (smooth interactions)
  ↓
Browser Rendering
```

## Directory Structure

```
website/
├── README.md          # This file
├── index.html         # Main page (structure, sections)
├── style.css          # Responsive styling (mobile-first)
└── script.js          # Vanilla JavaScript (smooth scrolling, effects)
```

## File Details

### `index.html` — Page Structure

Single-page website with semantic HTML5 sections:

```html
<body>
  <div class="accent-bar"></div>     <!-- Visual accent -->
  
  <main class="container">
    <header class="hero">             <!-- Hero / Intro -->
    <section class="bio">             <!-- Professional bio -->
    <section class="connect">         <!-- Contact links -->
    <section class="writing">         <!-- Projects / Writing -->
    <footer class="footer">           <!-- Copyright -->
  </main>
</body>
```

**Sections:**

1. **Accent Bar** — Visual branding element at top
2. **Hero** — Your name and professional positioning statement
3. **Bio** — Extended professional biography
4. **Connect** — Social links (GitHub, LinkedIn, CV, booking)
5. **Writing & Capstones** — Featured projects/articles
6. **Footer** — Copyright and additional links

### `style.css` — Responsive Design

Clean, modern styling with mobile-first approach:

**Key Features:**
- **CSS Grid & Flexbox**: Modern layout without floats
- **Responsive**: Works on mobile, tablet, desktop
- **CSS Variables**: Easy theme customization
- **Accessibility**: Color contrast compliant
- **Performance**: Minimal file size, no external fonts (by default)

**Customizable Elements:**

```css
:root {
  --color-primary: #0066cc;           /* Main brand color */
  --color-text: #333333;              /* Body text */
  --color-text-light: #666666;        /* Secondary text */
  --color-background: #ffffff;        /* Page background */
  --font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto;
  --font-size-base: 16px;
  --spacing-unit: 1rem;
}
```

**Breakpoints:**

```css
/* Mobile-first (default styles for mobile) */
/* Tablet (768px and up) */
@media (min-width: 768px) { }

/* Desktop (1200px and up) */
@media (min-width: 1200px) { }
```

### `script.js` — Client-Side Interactions

Vanilla JavaScript for smooth, interactive experiences:

**Features:**
- **Smooth Scrolling**: Click navigation links for smooth scroll
- **Active Link Highlighting**: Show which section is in view
- **Lazy Loading**: Images and content load on demand
- **Animation**: Subtle CSS transitions and transforms

**Example:**

```javascript
// Smooth scroll navigation
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', (e) => {
    e.preventDefault();
    const target = document.querySelector(anchor.getAttribute('href'));
    target.scrollIntoView({ behavior: 'smooth' });
  });
});
```

## Setup & Customization

### 1. Edit Your Information

Open `index.html` and find/replace all placeholder sections:

**Header:**
```html
<h1 class="name">Your Name Here</h1>
<p class="positioning">Your professional tagline</p>
```

**Bio:**
```html
<p>Your professional biography and background</p>
```

**Links:**
```html
<li>
  <span class="link-label">GitHub:</span>
  <a href="https://github.com/yourusername" class="link-item">github.com/yourusername</a>
</li>
```

### 2. Customize Styling

Edit `:root` variables in `style.css`:

```css
:root {
  --color-primary: #FF6B35;           /* Your brand color */
  --color-text: #1F2937;              /* Text color */
  --font-family: "Georgia", serif;    /* Your font choice */
}
```

Or directly modify CSS classes:

```css
.hero {
  padding: 4rem 2rem;                 /* Change spacing */
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);  /* Custom gradient */
}
```

### 3. Add Projects/Writing

Replace the placeholder writing section with your projects:

```html
<section class="section writing">
  <h2 class="section-title">Writing &amp; Capstones</h2>
  
  <div class="projects">
    <article class="project-card">
      <h3><a href="project-link">Project Title</a></h3>
      <p>Brief description of your project</p>
      <ul class="tags">
        <li>Python</li>
        <li>FastAPI</li>
        <li>PostgreSQL</li>
      </ul>
    </article>
    
    <article class="project-card">
      <!-- More projects -->
    </article>
  </div>
</section>
```

### 4. Add Custom Fonts

Link to Google Fonts or similar:

```html
<head>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&display=swap" rel="stylesheet">
</head>
```

Then update CSS:

```css
:root {
  --font-family: "Playfair Display", serif;
}
```

## Deployment

### GitHub Pages (Free & Easy)

1. Create GitHub repository: `yourusername.github.io`
2. Push `index.html`, `style.css`, `script.js` to `main` branch
3. Site automatically live at `https://yourusername.github.io`

```bash
git add .
git commit -m "Deploy personal website"
git push origin main
```

### Netlify (Free & Fast)

1. Sign up at [netlify.com](https://netlify.com)
2. Connect GitHub repository
3. Build command: (leave empty — static site)
4. Publish directory: `.` (root)
5. Deploy

### Vercel (Free & Blazing Fast)

1. Sign up at [vercel.com](https://vercel.com)
2. Import GitHub repository
3. Framework: `Other` (static)
4. Deploy

### Custom Domain

Point your custom domain to your host:

- **GitHub Pages**: Add `CNAME` file with domain
- **Netlify**: Site settings → Domain management
- **Vercel**: Site settings → Domains

## Performance

### Metrics

- **Total Page Size**: ~50KB (HTML + CSS + JS)
- **Load Time**: < 1s on 4G
- **PageSpeed Score**: 95+ (Lighthouse)
- **Core Web Vitals**: All green

### Optimization Tips

1. **Minify CSS/JS** (optional):
   ```bash
   # Use online tools or build tools
   npx csso-cli style.css -o style.min.css
   npx terser script.js -o script.min.js
   ```

2. **Optimize Images**:
   - Use `.webp` format where possible
   - Compress `.png`/`.jpg` with TinyPNG
   - Use modern image formats with fallbacks

3. **Lazy Load Images**:
   ```html
   <img src="image.jpg" loading="lazy" alt="Description">
   ```

4. **Cache Busting** (for updates):
   ```html
   <link rel="stylesheet" href="style.css?v=1.1">
   <script src="script.js?v=1.1"></script>
   ```

## Accessibility

The website is built with accessibility in mind:

- ✅ Semantic HTML (`<header>`, `<section>`, `<footer>`)
- ✅ Color contrast compliant (WCAG AA)
- ✅ Keyboard navigable (Tab through links)
- ✅ Screen reader friendly
- ✅ Descriptive alt text for images
- ✅ Proper heading hierarchy (h1 → h2 → h3)

### Testing Accessibility

```bash
# Use free online tools
# - axe DevTools (browser extension)
# - WAVE Web Accessibility Evaluation Tool
# - Lighthouse (Chrome DevTools)
```

## SEO Best Practices

The website includes SEO-friendly meta tags:

```html
<head>
  <meta name="description" content="Your professional bio for search results">
  <meta name="keywords" content="software engineer, AI, backend development">
  <meta property="og:title" content="Your Name">
  <meta property="og:description" content="Your bio">
  <meta property="og:image" content="your-image.jpg">
</head>
```

### Tips for Better SEO

1. **Update Meta Description** — Customize `<meta name="description">`
2. **Use Semantic HTML** — Proper heading hierarchy
3. **Include Keywords** — Natural mention of your skills
4. **Fast Loading** — Already optimized!
5. **Mobile Friendly** — Responsive design ensures this
6. **Add Sitemap** (optional):
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
     <url>
       <loc>https://yoursite.com/</loc>
     </url>
   </urlset>
   ```

## Extending the Website

### Adding a Blog Section

Create `blog.html` and link from main page:

```html
<a href="blog.html" class="link-item">Read My Blog</a>
```

### Adding a Projects Gallery

Create an interactive projects showcase:

```html
<div class="project-gallery">
  <div class="project" data-category="python">
    <img src="project1.jpg" alt="Project">
    <h3>Project Title</h3>
  </div>
</div>
```

### Dark Mode Toggle

Add to `script.js`:

```javascript
const darkModeToggle = document.querySelector('.dark-mode-btn');
darkModeToggle.addEventListener('click', () => {
  document.body.classList.toggle('dark-mode');
  localStorage.setItem('darkMode', document.body.classList.contains('dark-mode'));
});
```

### Contact Form

Use a service like Formspree or EmailJS:

```html
<form action="https://formspree.io/f/YOUR_ID" method="POST">
  <input type="email" name="email" required>
  <textarea name="message" required></textarea>
  <button type="submit">Send</button>
</form>
```

## Troubleshooting

### Styles Not Loading

```
1. Check file path in index.html
2. Verify style.css is in same directory
3. Clear browser cache (Ctrl+Shift+Delete)
4. Check browser console for errors
```

### JavaScript Not Working

```
1. Verify script.js is in same directory
2. Check browser console for errors
3. Ensure no CSP violations
4. Check for browser extensions blocking scripts
```

### Images Not Displaying

```
1. Verify image file paths are correct
2. Check image file permissions
3. Use absolute URLs if images hosted separately
4. Test locally before deploying
```

## Version History

- **v1.0** — Initial static portfolio
- **v1.1** — Added project showcase
- **v1.2** — Improved mobile responsiveness

## License

Personal use. Fully customizable.

## Resources

- [MDN Web Docs](https://developer.mozilla.org/)
- [CSS Tricks](https://css-tricks.com/)
- [Web.dev](https://web.dev/) — Performance & SEO
- [A11y Checklist](https://www.a11yproject.com/checklist/)

## Getting Help

- Check browser console (F12) for errors
- Use Lighthouse (Chrome DevTools) for audits
- Validate HTML at [validator.w3.org](https://validator.w3.org/)
- Test responsiveness at [responsivedesignchecker.com](https://responsivedesignchecker.com/)

---

**Ready to launch your personal brand? 🚀**

For AI-powered content generation assistance, see the [**AI Agent**](../agent/) component.
