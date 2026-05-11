# Tradeict Network - Design System Guidelines

## GRADIENT RESTRICTION RULE

**CRITICAL: Read and follow these gradient rules strictly**

- NEVER use dark/saturated gradient combos (e.g., purple/pink, blue-500 to purple-600) on any UI element
- NEVER let gradients cover more than 20% of the viewport
- NEVER apply gradients to text-heavy content or reading areas
- NEVER use gradients on small UI elements (<100px width)
- NEVER stack multiple gradient layers in the same viewport
- Prohibited gradients: blue-500 to purple-600, purple-500 to pink-500, green-500 to blue-500, red to pink

**ENFORCEMENT RULE:**
IF gradient area exceeds 20% of viewport OR impacts readability
THEN fallback to solid colors or simple, two-color light gradients

**ALLOWED GRADIENT USAGE:**
- Hero/landing sections (background only, ensure text readability)
- Large CTA buttons (light/simple gradients only)
- Decorative overlays and accent visuals
- Section backgrounds (not content blocks)

---

## Brand Identity & Visual Personality

**Brand Attributes:**
- **Trustworthy**: Professional fintech platform for serious investors
- **Modern**: Contemporary design with clean aesthetics
- **Accessible**: Designed for Indian market with clear hierarchy
- **Premium**: High-quality feel without being ostentatious
- **Transparent**: Clear communication of financial data

**Design Personality:**
- Clean, professional fintech aesthetic
- Mobile-first with responsive scaling
- Data-driven with clear visual hierarchy
- Trust-building through consistent design patterns
- Indian market sensibility (₹ symbol, numbering format)

---

## Color System

### Primary Colors

```css
/* Primary Brand Color - Trust & Stability */
--primary: #0C7EE8;           /* Main brand blue */
--primary-hover: #0A6BC7;     /* Hover state */
--primary-active: #0858A6;    /* Active/pressed state */
--primary-light: #E6F4FF;     /* Light background */
--primary-dark: #064785;      /* Dark variant */

/* Success - Growth & Profit */
--success: #10B981;           /* Green for positive values */
--success-light: #D1FAE5;     /* Light background */
--success-dark: #059669;      /* Dark variant */

/* Warning - Alerts & Caution */
--warning: #F59E0B;           /* Amber for warnings */
--warning-light: #FEF3C7;     /* Light background */
--warning-dark: #D97706;      /* Dark variant */

/* Error - Danger & Loss */
--error: #EF4444;             /* Red for negative values */
--error-light: #FEE2E2;       /* Light background */
--error-dark: #DC2626;        /* Dark variant */
```

### Neutral Colors

```css
/* Light Mode (Default) */
--background: #FFFFFF;        /* Main background */
--surface: #F9FAFB;           /* Card/surface background */
--surface-elevated: #FFFFFF;  /* Elevated cards */
--border: #E5E7EB;            /* Borders and dividers */
--border-light: #F3F4F6;      /* Subtle borders */

/* Text Colors */
--text-primary: #111827;      /* Primary text */
--text-secondary: #6B7280;    /* Secondary text */
--text-tertiary: #9CA3AF;     /* Tertiary/disabled text */
--text-inverse: #FFFFFF;      /* Text on dark backgrounds */

/* Dark Mode Support */
--dark-background: #0F172A;   /* Main background */
--dark-surface: #1E293B;      /* Card/surface background */
--dark-surface-elevated: #334155; /* Elevated cards */
--dark-border: #334155;       /* Borders and dividers */
--dark-text-primary: #F1F5F9; /* Primary text */
--dark-text-secondary: #94A3B8; /* Secondary text */
--dark-text-tertiary: #64748B; /* Tertiary text */
```

### Semantic Colors

```css
/* Financial Data Colors */
--profit-positive: #10B981;   /* Positive returns */
--profit-negative: #EF4444;   /* Negative returns */
--neutral-gray: #6B7280;      /* Neutral/no change */

/* Status Colors */
--status-active: #10B981;     /* Active plans/investments */
--status-pending: #F59E0B;    /* Pending actions */
--status-inactive: #9CA3AF;   /* Inactive/expired */
--status-verified: #0C7EE8;   /* KYC verified */
```

### Gradient Usage (Limited)

```css
/* Hero Section Only - Light Gradients */
--gradient-hero: linear-gradient(135deg, #E6F4FF 0%, #FFFFFF 50%, #F0FDF4 100%);

/* CTA Button Gradient (Optional) */
--gradient-cta: linear-gradient(135deg, #0C7EE8 0%, #0A6BC7 100%);

/* Card Accent (Subtle) */
--gradient-card-accent: linear-gradient(180deg, rgba(12, 126, 232, 0.05) 0%, rgba(12, 126, 232, 0) 100%);
```

**Color Contrast Requirements:**
- All text must meet WCAG AA standards (4.5:1 for normal text, 3:1 for large text)
- Primary blue (#0C7EE8) on white background: ✓ Passes
- Success green (#10B981) on white background: ✓ Passes
- Error red (#EF4444) on white background: ✓ Passes
- Always test color combinations before implementation

---

## Typography System

### Font Families

**Primary Font: Inter**
- Clean, professional sans-serif
- Excellent readability for financial data
- Wide range of weights (400, 500, 600, 700)
- Optimized for digital screens

**Secondary Font: Space Grotesk**
- Used for headings and emphasis
- Modern, geometric sans-serif
- Weights: 500, 600, 700

**Monospace Font: JetBrains Mono**
- For financial figures, account numbers, transaction IDs
- Clear distinction of numbers
- Weight: 400, 500

```css
/* Font Family Definitions */
--font-primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
--font-heading: 'Space Grotesk', 'Inter', sans-serif;
--font-mono: 'JetBrains Mono', 'Courier New', monospace;
```

### Font Sizes & Hierarchy

```css
/* Mobile-First Typography Scale */
--text-xs: 0.75rem;      /* 12px - Small labels, captions */
--text-sm: 0.875rem;     /* 14px - Secondary text, metadata */
--text-base: 1rem;       /* 16px - Body text, default */
--text-lg: 1.125rem;     /* 18px - Emphasized body text */
--text-xl: 1.25rem;      /* 20px - Small headings */
--text-2xl: 1.5rem;      /* 24px - Section headings */
--text-3xl: 1.875rem;    /* 30px - Page headings */
--text-4xl: 2.25rem;     /* 36px - Hero headings (mobile) */
--text-5xl: 3rem;        /* 48px - Hero headings (tablet) */
--text-6xl: 3.75rem;     /* 60px - Hero headings (desktop) */

/* Financial Data Sizes */
--text-currency-sm: 1.25rem;   /* 20px - Small amounts */
--text-currency-md: 1.875rem;  /* 30px - Medium amounts */
--text-currency-lg: 2.5rem;    /* 40px - Large amounts */
```

### Typography Usage

**H1 - Main Page Headings**
```css
font-family: var(--font-heading);
font-size: var(--text-4xl);  /* Mobile */
font-weight: 700;
line-height: 1.2;
letter-spacing: -0.02em;

@media (min-width: 768px) {
  font-size: var(--text-5xl);  /* Tablet */
}

@media (min-width: 1024px) {
  font-size: var(--text-6xl);  /* Desktop */
}
```

**H2 - Section Headings**
```css
font-family: var(--font-heading);
font-size: var(--text-2xl);  /* Mobile */
font-weight: 600;
line-height: 1.3;

@media (min-width: 768px) {
  font-size: var(--text-3xl);  /* Tablet+ */
}
```

**H3 - Subsection Headings**
```css
font-family: var(--font-primary);
font-size: var(--text-xl);
font-weight: 600;
line-height: 1.4;
```

**Body Text**
```css
font-family: var(--font-primary);
font-size: var(--text-base);  /* Mobile */
font-weight: 400;
line-height: 1.6;

@media (min-width: 768px) {
  font-size: var(--text-lg);  /* Tablet+ */
}
```

**Financial Data Display**
```css
font-family: var(--font-mono);
font-size: var(--text-currency-md);
font-weight: 600;
letter-spacing: -0.01em;
color: var(--text-primary);
```

**Indian Currency Format**
- Always use ₹ symbol (not Rs. or INR)
- Format: ₹1,00,000 (Indian numbering system with commas)
- Decimal places: ₹1,00,000.00 for exact amounts
- Use monospace font for alignment

---

## Spacing System

### Base Spacing Scale

```css
/* 4px base unit system */
--space-1: 0.25rem;   /* 4px */
--space-2: 0.5rem;    /* 8px */
--space-3: 0.75rem;   /* 12px */
--space-4: 1rem;      /* 16px */
--space-5: 1.25rem;   /* 20px */
--space-6: 1.5rem;    /* 24px */
--space-8: 2rem;      /* 32px */
--space-10: 2.5rem;   /* 40px */
--space-12: 3rem;     /* 48px */
--space-16: 4rem;     /* 64px */
--space-20: 5rem;     /* 80px */
--space-24: 6rem;     /* 96px */
```

### Component Spacing

**Card Padding:**
- Mobile: `padding: var(--space-4);` (16px)
- Tablet+: `padding: var(--space-6);` (24px)

**Section Spacing:**
- Mobile: `margin-bottom: var(--space-12);` (48px)
- Desktop: `margin-bottom: var(--space-16);` (64px)

**Element Spacing:**
- Between elements: `gap: var(--space-4);` (16px)
- Between sections: `gap: var(--space-8);` (32px)

---

## Component Patterns

### Buttons

**Primary Button (CTA)**
```css
/* Style */
background: var(--primary);
color: var(--text-inverse);
border: none;
border-radius: 8px;
padding: 12px 24px;
font-family: var(--font-primary);
font-size: var(--text-base);
font-weight: 600;
cursor: pointer;
transition: background 0.2s ease, transform 0.1s ease;

/* Hover */
background: var(--primary-hover);
transform: translateY(-1px);

/* Active */
background: var(--primary-active);
transform: translateY(0);

/* Disabled */
background: var(--border);
color: var(--text-tertiary);
cursor: not-allowed;
```

**Secondary Button**
```css
background: transparent;
color: var(--primary);
border: 2px solid var(--primary);
border-radius: 8px;
padding: 10px 22px;
font-weight: 600;
transition: background 0.2s ease, color 0.2s ease;

/* Hover */
background: var(--primary-light);
```

**Ghost Button**
```css
background: transparent;
color: var(--text-secondary);
border: none;
padding: 8px 16px;
font-weight: 500;
transition: color 0.2s ease, background 0.2s ease;

/* Hover */
color: var(--primary);
background: var(--primary-light);
```

**Button Sizes:**
- Small: `padding: 8px 16px; font-size: var(--text-sm);`
- Medium: `padding: 12px 24px; font-size: var(--text-base);`
- Large: `padding: 16px 32px; font-size: var(--text-lg);`

**Button Shape:**
- Border radius: 8px (medium rounded corners)
- Professional, not too playful

### Cards

**Standard Card**
```css
background: var(--surface-elevated);
border: 1px solid var(--border);
border-radius: 12px;
padding: var(--space-6);
box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
transition: box-shadow 0.2s ease, transform 0.2s ease;

/* Hover (for interactive cards) */
box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
transform: translateY(-2px);
```

**Dashboard Metric Card**
```css
background: var(--surface-elevated);
border: 1px solid var(--border);
border-radius: 12px;
padding: var(--space-6);
display: flex;
flex-direction: column;
gap: var(--space-3);

/* Card Header */
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-title {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

/* Card Value */
.card-value {
  font-family: var(--font-mono);
  font-size: var(--text-currency-md);
  font-weight: 600;
  color: var(--text-primary);
}

/* Card Change Indicator */
.card-change {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-sm);
  font-weight: 500;
}

.card-change.positive {
  color: var(--success);
}

.card-change.negative {
  color: var(--error);
}
```

**Investment Plan Card**
```css
background: var(--surface-elevated);
border: 2px solid var(--border);
border-radius: 16px;
padding: var(--space-8);
position: relative;
overflow: hidden;

/* Premium Plan Highlight */
.plan-card.premium {
  border-color: var(--primary);
  background: linear-gradient(180deg, var(--primary-light) 0%, var(--surface-elevated) 100%);
}

/* Plan Badge */
.plan-badge {
  position: absolute;
  top: var(--space-4);
  right: var(--space-4);
  background: var(--primary);
  color: var(--text-inverse);
  padding: var(--space-2) var(--space-4);
  border-radius: 20px;
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
}
```

### Tables

**Transaction Table**
```css
/* Table Container */
.table-container {
  background: var(--surface-elevated);
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
}

/* Table */
table {
  width: 100%;
  border-collapse: collapse;
}

/* Table Header */
thead {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}

th {
  padding: var(--space-4);
  text-align: left;
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

/* Table Body */
tbody tr {
  border-bottom: 1px solid var(--border-light);
  transition: background 0.15s ease;
}

tbody tr:hover {
  background: var(--surface);
}

tbody tr:last-child {
  border-bottom: none;
}

td {
  padding: var(--space-4);
  font-size: var(--text-base);
  color: var(--text-primary);
}

/* Financial Data Cells */
td.amount {
  font-family: var(--font-mono);
  font-weight: 600;
}

td.positive {
  color: var(--success);
}

td.negative {
  color: var(--error);
}

/* Mobile Responsive */
@media (max-width: 768px) {
  /* Stack table rows as cards */
  table, thead, tbody, th, td, tr {
    display: block;
  }
  
  thead {
    display: none;
  }
  
  tr {
    margin-bottom: var(--space-4);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: var(--space-4);
  }
  
  td {
    padding: var(--space-2) 0;
    display: flex;
    justify-content: space-between;
  }
  
  td:before {
    content: attr(data-label);
    font-weight: 600;
    color: var(--text-secondary);
  }
}
```

### Forms & Inputs

**Input Field**
```css
input, textarea, select {
  width: 100%;
  padding: var(--space-3) var(--space-4);
  font-family: var(--font-primary);
  font-size: var(--text-base);
  color: var(--text-primary);
  background: var(--background);
  border: 1px solid var(--border);
  border-radius: 8px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

input:focus, textarea:focus, select:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-light);
}

input:disabled, textarea:disabled, select:disabled {
  background: var(--surface);
  color: var(--text-tertiary);
  cursor: not-allowed;
}

/* Error State */
input.error, textarea.error, select.error {
  border-color: var(--error);
}

input.error:focus, textarea.error:focus, select.error:focus {
  box-shadow: 0 0 0 3px var(--error-light);
}
```

**Label**
```css
label {
  display: block;
  margin-bottom: var(--space-2);
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-primary);
}

label.required:after {
  content: ' *';
  color: var(--error);
}
```

**Helper Text**
```css
.helper-text {
  margin-top: var(--space-2);
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.error-text {
  margin-top: var(--space-2);
  font-size: var(--text-sm);
  color: var(--error);
  display: flex;
  align-items: center;
  gap: var(--space-1);
}
```

### Badges & Status Indicators

**Badge**
```css
.badge {
  display: inline-flex;
  align-items: center;
  padding: var(--space-1) var(--space-3);
  border-radius: 12px;
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.badge.success {
  background: var(--success-light);
  color: var(--success-dark);
}

.badge.warning {
  background: var(--warning-light);
  color: var(--warning-dark);
}

.badge.error {
  background: var(--error-light);
  color: var(--error-dark);
}

.badge.info {
  background: var(--primary-light);
  color: var(--primary-dark);
}

.badge.neutral {
  background: var(--surface);
  color: var(--text-secondary);
  border: 1px solid var(--border);
}
```

**Status Dot**
```css
.status-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: var(--space-2);
}

.status-dot.active {
  background: var(--success);
}

.status-dot.pending {
  background: var(--warning);
}

.status-dot.inactive {
  background: var(--text-tertiary);
}
```

### Progress Indicators

**Progress Bar**
```css
.progress-container {
  width: 100%;
  height: 8px;
  background: var(--surface);
  border-radius: 4px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background: var(--primary);
  border-radius: 4px;
  transition: width 0.3s ease;
}

.progress-bar.success {
  background: var(--success);
}

.progress-bar.warning {
  background: var(--warning);
}

/* With Label */
.progress-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.progress-label {
  display: flex;
  justify-content: space-between;
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.progress-value {
  font-weight: 600;
  color: var(--text-primary);
}
```

**Milestone Progress**
```css
.milestone-progress {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.milestone-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  position: relative;
}

.milestone-circle {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--surface);
  border: 2px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  color: var(--text-secondary);
  z-index: 1;
}

.milestone-step.completed .milestone-circle {
  background: var(--success);
  border-color: var(--success);
  color: var(--text-inverse);
}

.milestone-step.active .milestone-circle {
  background: var(--primary);
  border-color: var(--primary);
  color: var(--text-inverse);
}

.milestone-line {
  position: absolute;
  top: 20px;
  left: 50%;
  width: 100%;
  height: 2px;
  background: var(--border);
  z-index: 0;
}

.milestone-step.completed .milestone-line {
  background: var(--success);
}
```

### Alerts & Notifications

**Alert Banner**
```css
.alert {
  padding: var(--space-4);
  border-radius: 8px;
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  font-size: var(--text-sm);
}

.alert-icon {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
}

.alert-content {
  flex: 1;
}

.alert-title {
  font-weight: 600;
  margin-bottom: var(--space-1);
}

.alert.info {
  background: var(--primary-light);
  color: var(--primary-dark);
  border: 1px solid var(--primary);
}

.alert.success {
  background: var(--success-light);
  color: var(--success-dark);
  border: 1px solid var(--success);
}

.alert.warning {
  background: var(--warning-light);
  color: var(--warning-dark);
  border: 1px solid var(--warning);
}

.alert.error {
  background: var(--error-light);
  color: var(--error-dark);
  border: 1px solid var(--error);
}
```

**Disclaimer Banner (Persistent)**
```css
.disclaimer-banner {
  background: var(--warning-light);
  border-left: 4px solid var(--warning);
  padding: var(--space-3) var(--space-4);
  font-size: var(--text-sm);
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.disclaimer-icon {
  flex-shrink: 0;
  color: var(--warning);
}

.disclaimer-text {
  flex: 1;
  line-height: 1.5;
}
```

### Navigation

**Mobile Bottom Navigation**
```css
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: var(--surface-elevated);
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: space-around;
  padding: var(--space-2) 0;
  z-index: 100;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-2);
  color: var(--text-secondary);
  text-decoration: none;
  transition: color 0.2s ease;
}

.nav-item.active {
  color: var(--primary);
}

.nav-icon {
  width: 24px;
  height: 24px;
}

.nav-label {
  font-size: var(--text-xs);
  font-weight: 500;
}
```

**Top Navigation Bar**
```css
.top-nav {
  position: sticky;
  top: 0;
  background: var(--surface-elevated);
  border-bottom: 1px solid var(--border);
  padding: var(--space-4);
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 100;
}

.nav-logo {
  font-family: var(--font-heading);
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--primary);
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}
```

### Modals & Dialogs

**Modal Overlay**
```css
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-4);
  z-index: 1000;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
```

**Modal Content**
```css
.modal {
  background: var(--surface-elevated);
  border-radius: 16px;
  max-width: 500px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.modal-header {
  padding: var(--space-6);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.modal-title {
  font-family: var(--font-heading);
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text-primary);
}

.modal-close {
  background: transparent;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  padding: var(--space-2);
  transition: color 0.2s ease;
}

.modal-close:hover {
  color: var(--text-primary);
}

.modal-body {
  padding: var(--space-6);
}

.modal-footer {
  padding: var(--space-6);
  border-top: 1px solid var(--border);
  display: flex;
  gap: var(--space-3);
  justify-content: flex-end;
}
```

---

## Layout Patterns

### Grid System

**Container**
```css
.container {
  width: 100%;
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 var(--space-4);
}

@media (min-width: 768px) {
  .container {
    padding: 0 var(--space-6);
  }
}

@media (min-width: 1024px) {
  .container {
    padding: 0 var(--space-8);
  }
}
```

**Dashboard Grid**
```css
.dashboard-grid {
  display: grid;
  gap: var(--space-4);
  grid-template-columns: 1fr;
}

@media (min-width: 640px) {
  .dashboard-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .dashboard-grid {
    grid-template-columns: repeat(4, 1fr);
    gap: var(--space-6);
  }
}
```

**Two-Column Layout**
```css
.two-column {
  display: grid;
  gap: var(--space-6);
  grid-template-columns: 1fr;
}

@media (min-width: 1024px) {
  .two-column {
    grid-template-columns: 2fr 1fr;
    gap: var(--space-8);
  }
}
```

### Mobile-First Responsive Breakpoints

```css
/* Mobile: 0-639px (default) */
/* Tablet: 640px-1023px */
@media (min-width: 640px) { }

/* Desktop: 1024px+ */
@media (min-width: 1024px) { }

/* Large Desktop: 1280px+ */
@media (min-width: 1280px) { }
```

---

## Micro-Interactions & Motion

### Animation Principles

**Timing Functions:**
```css
--ease-in: cubic-bezier(0.4, 0, 1, 1);
--ease-out: cubic-bezier(0, 0, 0.2, 1);
--ease-in-out: cubic-bezier(0.4, 0, 0.2, 1);
--ease-bounce: cubic-bezier(0.68, -0.55, 0.265, 1.55);
```

**Duration:**
```css
--duration-fast: 150ms;
--duration-normal: 250ms;
--duration-slow: 350ms;
```

### Button Interactions

```css
button {
  transition: 
    background var(--duration-fast) var(--ease-out),
    transform var(--duration-fast) var(--ease-out),
    box-shadow var(--duration-fast) var(--ease-out);
}

button:hover {
  transform: translateY(-1px);
}

button:active {
  transform: translateY(0);
}
```

### Card Hover Effects

```css
.card-interactive {
  transition: 
    box-shadow var(--duration-normal) var(--ease-out),
    transform var(--duration-normal) var(--ease-out);
}

.card-interactive:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  transform: translateY(-4px);
}
```

### Loading States

**Skeleton Loader**
```css
.skeleton {
  background: linear-gradient(
    90deg,
    var(--surface) 0%,
    var(--border-light) 50%,
    var(--surface) 100%
  );
  background-size: 200% 100%;
  animation: skeleton-loading 1.5s ease-in-out infinite;
  border-radius: 4px;
}

@keyframes skeleton-loading {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
```

**Spinner**
```css
.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border);
  border-top-color: var(--primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
```

### Page Transitions

```css
.page-enter {
  opacity: 0;
  transform: translateY(20px);
}

.page-enter-active {
  opacity: 1;
  transform: translateY(0);
  transition: opacity var(--duration-normal) var(--ease-out),
              transform var(--duration-normal) var(--ease-out);
}

.page-exit {
  opacity: 1;
}

.page-exit-active {
  opacity: 0;
  transition: opacity var(--duration-fast) var(--ease-in);
}
```

---

## Shadcn/UI Components to Use

### Core Components (from /app/frontend/src/components/ui/)

**Required Components:**
1. **Button** - Primary, secondary, ghost variants
2. **Card** - Dashboard metrics, investment plans
3. **Input** - Form fields, search
4. **Label** - Form labels
5. **Badge** - Status indicators
6. **Alert** - Notifications, disclaimers
7. **Dialog** - Modals for confirmations
8. **Table** - Transaction history, network tree
9. **Tabs** - Switching between wallet types
10. **Progress** - Milestone tracking
11. **Select** - Dropdowns for filters
12. **Textarea** - Support tickets
13. **Toast** (Sonner) - Success/error messages
14. **Skeleton** - Loading states
15. **Avatar** - User profiles
16. **Separator** - Visual dividers

### Chart Components (Recharts Integration)

**Install Recharts:**
```bash
npm install recharts
```

**Chart Types to Use:**
1. **Line Chart** - Profit trends over time
2. **Area Chart** - Portfolio growth
3. **Bar Chart** - Monthly earnings comparison
4. **Pie Chart** - Investment distribution
5. **Composed Chart** - Multiple data series

**Example Line Chart Component:**
```javascript
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const ProfitChart = ({ data }) => {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis 
          dataKey="month" 
          stroke="var(--text-secondary)"
          style={{ fontSize: '12px' }}
        />
        <YAxis 
          stroke="var(--text-secondary)"
          style={{ fontSize: '12px' }}
        />
        <Tooltip 
          contentStyle={{
            background: 'var(--surface-elevated)',
            border: '1px solid var(--border)',
            borderRadius: '8px'
          }}
        />
        <Line 
          type="monotone" 
          dataKey="profit" 
          stroke="var(--primary)" 
          strokeWidth={2}
          dot={{ fill: 'var(--primary)', r: 4 }}
          activeDot={{ r: 6 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
};
```

---

## Special Fintech UI Elements

### Arbitrage Feed Ticker

```css
.arbitrage-ticker {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: var(--space-3);
  overflow: hidden;
}

.ticker-content {
  display: flex;
  gap: var(--space-6);
  animation: scroll-left 30s linear infinite;
}

@keyframes scroll-left {
  0% { transform: translateX(0); }
  100% { transform: translateX(-50%); }
}

.ticker-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  white-space: nowrap;
}

.ticker-pair {
  font-weight: 600;
  color: var(--text-primary);
}

.ticker-price {
  font-family: var(--font-mono);
  color: var(--text-secondary);
}

.ticker-change {
  font-size: var(--text-sm);
  font-weight: 600;
}

.ticker-change.positive {
  color: var(--success);
}

.ticker-change.negative {
  color: var(--error);
}
```

### Network Tree Visualization

```css
.network-tree {
  background: var(--surface-elevated);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: var(--space-6);
  overflow-x: auto;
}

.tree-node {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
}

.node-card {
  background: var(--background);
  border: 2px solid var(--border);
  border-radius: 8px;
  padding: var(--space-3);
  min-width: 120px;
  text-align: center;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.node-card.active {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-light);
}

.node-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--primary-light);
  color: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  margin: 0 auto var(--space-2);
}

.node-name {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-primary);
}

.node-level {
  font-size: var(--text-xs);
  color: var(--text-secondary);
}

.tree-connections {
  display: flex;
  gap: var(--space-4);
  margin-top: var(--space-4);
}
```

### KYC Document Upload

```css
.upload-area {
  border: 2px dashed var(--border);
  border-radius: 12px;
  padding: var(--space-8);
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s ease, background 0.2s ease;
}

.upload-area:hover {
  border-color: var(--primary);
  background: var(--primary-light);
}

.upload-area.dragging {
  border-color: var(--primary);
  background: var(--primary-light);
}

.upload-icon {
  width: 48px;
  height: 48px;
  margin: 0 auto var(--space-4);
  color: var(--text-secondary);
}

.upload-text {
  font-size: var(--text-base);
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.upload-hint {
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.uploaded-file {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  margin-top: var(--space-3);
}

.file-info {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.file-icon {
  color: var(--primary);
}

.file-name {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-primary);
}

.file-size {
  font-size: var(--text-xs);
  color: var(--text-secondary);
}
```

### Wallet Balance Display

```css
.wallet-card {
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  border-radius: 16px;
  padding: var(--space-6);
  color: var(--text-inverse);
  position: relative;
  overflow: hidden;
}

.wallet-card::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%);
  pointer-events: none;
}

.wallet-label {
  font-size: var(--text-sm);
  font-weight: 500;
  opacity: 0.9;
  margin-bottom: var(--space-2);
}

.wallet-balance {
  font-family: var(--font-mono);
  font-size: var(--text-currency-lg);
  font-weight: 700;
  margin-bottom: var(--space-4);
}

.wallet-actions {
  display: flex;
  gap: var(--space-3);
}

.wallet-action-btn {
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: var(--text-inverse);
  padding: var(--space-2) var(--space-4);
  border-radius: 8px;
  font-size: var(--text-sm);
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s ease;
}

.wallet-action-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}
```

---

## Accessibility Guidelines

### WCAG AA Compliance

**Color Contrast:**
- Normal text (< 18px): Minimum 4.5:1 contrast ratio
- Large text (≥ 18px or ≥ 14px bold): Minimum 3:1 contrast ratio
- UI components and graphics: Minimum 3:1 contrast ratio

**Focus States:**
```css
*:focus-visible {
  outline: 2px solid var(--primary);
  outline-offset: 2px;
}

button:focus-visible,
input:focus-visible,
select:focus-visible,
textarea:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--primary-light);
}
```

**Keyboard Navigation:**
- All interactive elements must be keyboard accessible
- Tab order should follow logical flow
- Skip links for main content navigation

**Screen Reader Support:**
- Use semantic HTML elements
- Provide alt text for images
- Use ARIA labels where necessary
- Announce dynamic content changes

**Touch Targets:**
- Minimum size: 44x44px for mobile
- Adequate spacing between interactive elements

---

## Data-TestID Conventions

**All interactive and key informational elements MUST include `data-testid` attributes for automated testing.**

### Naming Convention

Use kebab-case that defines the element's role, not appearance:
- Format: `[page/section]-[element-type]-[specific-identifier]`
- Example: `dashboard-card-portfolio`, `login-form-submit-button`

### Common TestIDs

**Dashboard:**
- `dashboard-card-portfolio`
- `dashboard-card-profits`
- `dashboard-card-network`
- `dashboard-card-arbitrage`
- `dashboard-chart-profit-trend`

**Investment Plans:**
- `plan-card-prime`
- `plan-card-premium`
- `plan-invest-button-prime`
- `plan-invest-button-premium`

**Wallet:**
- `wallet-balance-capital`
- `wallet-balance-earnings`
- `wallet-button-withdraw`
- `wallet-button-transfer`

**Forms:**
- `login-form-email-input`
- `login-form-password-input`
- `login-form-submit-button`
- `kyc-form-document-upload`
- `kyc-form-submit-button`

**Navigation:**
- `nav-link-dashboard`
- `nav-link-invest`
- `nav-link-wallet`
- `nav-link-network`
- `nav-link-profile`

**Modals:**
- `modal-confirm-investment`
- `modal-close-button`
- `modal-confirm-button`
- `modal-cancel-button`

**Alerts:**
- `alert-success-message`
- `alert-error-message`
- `disclaimer-banner-earnings`

---

## Image Assets

### Image URLs by Category

**Hero Section / Landing:**
- Professional team collaboration: `https://images.unsplash.com/photo-1628495073765-e7fdbb7c25fc`
- Modern office space: `https://images.unsplash.com/photo-1566112718365-4c8ccbedc3d9`
- Business team: `https://images.unsplash.com/photo-1637176594832-97454dc84edf`

**Financial Growth / Investment:**
- Growth concept (blocks): `https://images.unsplash.com/photo-1730382624709-81e52dd294d4`
- Investment strategy: `https://images.unsplash.com/photo-1730382624761-af8112d26209`
- Financial planning: `https://images.pexels.com/photos/5716001/pexels-photo-5716001.jpeg`
- Data analysis: `https://images.pexels.com/photos/5716032/pexels-photo-5716032.jpeg`
- Mobile trading: `https://images.pexels.com/photos/6802049/pexels-photo-6802049.jpeg`

**Mobile App / Technology:**
- Modern smartphone: `https://images.unsplash.com/photo-1758770478125-4850521fd941`
- iPhone interface: `https://images.unsplash.com/photo-1758786977080-a5e60a3f843c`
- Mobile app usage: `https://images.pexels.com/photos/1092671/pexels-photo-1092671.jpeg`
- App interface: `https://images.pexels.com/photos/5081930/pexels-photo-5081930.jpeg`

**Usage Guidelines:**
- Use hero images at 1920x1080px minimum resolution
- Optimize images for web (WebP format preferred)
- Provide alt text for accessibility
- Use lazy loading for below-the-fold images

---

## Additional Libraries & Integrations

### Required Libraries

**1. Recharts (Charts & Graphs)**
```bash
npm install recharts
```
- Use for all data visualizations
- Line charts for profit trends
- Area charts for portfolio growth
- Bar charts for comparisons
- Pie charts for distribution

**2. Framer Motion (Animations)**
```bash
npm install framer-motion
```
- Page transitions
- Card entrance animations
- Micro-interactions
- Scroll-triggered animations

**3. React Icons (Icon Library)**
```bash
npm install react-icons
```
- Use Lucide React icons (already installed)
- Consistent icon style throughout
- 24px default size for UI icons

**4. Date-fns (Date Formatting)**
```bash
npm install date-fns
```
- Format dates in Indian format (DD/MM/YYYY)
- Relative time for transactions
- Timezone handling

**5. React Hook Form (Form Management)**
```bash
npm install react-hook-form
```
- Form validation
- Error handling
- Performance optimization

**6. Zod (Schema Validation)**
```bash
npm install zod
```
- Type-safe validation
- Integration with React Hook Form
- API response validation

### Optional Enhancements

**1. React Virtualized (Large Lists)**
```bash
npm install react-virtualized
```
- Use for network tree with 1000+ nodes
- Transaction history pagination

**2. React Confetti (Milestone Celebrations)**
```bash
npm install react-confetti
```
- Celebrate milestone achievements
- Investment success animations

---

## Instructions for Main Agent

### Implementation Priority

**Phase 1: Core Setup**
1. Set up CSS custom properties (design tokens)
2. Configure Tailwind with custom colors
3. Install required libraries (Recharts, Framer Motion)
4. Create base layout components (Container, Grid)

**Phase 2: Component Library**
1. Implement Shadcn/UI components
2. Create custom fintech components (Wallet Card, Arbitrage Ticker)
3. Build form components with validation
4. Implement chart components with Recharts

**Phase 3: Pages & Features**
1. Dashboard with metric cards and charts
2. Investment plans page
3. Wallet with Capital/Earnings separation
4. Network tree visualization
5. KYC document upload
6. Support ticket system

**Phase 4: Polish & Optimization**
1. Add micro-interactions and animations
2. Implement loading states and skeletons
3. Add error boundaries and fallbacks
4. Optimize performance (lazy loading, code splitting)
5. Test accessibility (keyboard navigation, screen readers)
6. Add data-testid attributes to all interactive elements

### Key Implementation Notes

**Mobile-First Approach:**
- Start with mobile layout (320px-640px)
- Scale up to tablet (640px-1024px)
- Enhance for desktop (1024px+)
- Test on actual devices

**Indian Market Specifics:**
- Use ₹ symbol consistently
- Format numbers with Indian numbering system (₹1,00,000)
- Use DD/MM/YYYY date format
- Consider regional language support (future)

**Performance Considerations:**
- Lazy load images and heavy components
- Use React.memo for expensive components
- Implement virtual scrolling for large lists
- Optimize bundle size with code splitting

**Security & Trust:**
- Display security badges prominently
- Show SSL/encryption indicators
- Implement 2FA UI components
- Clear privacy policy links

**Financial Data Display:**
- Always use monospace font for numbers
- Show positive values in green, negative in red
- Include percentage changes with arrows
- Display timestamps for all transactions

**Error Handling:**
- Graceful error messages
- Retry mechanisms for failed API calls
- Offline state indicators
- Form validation with clear error messages

### Testing Checklist

- [ ] All colors meet WCAG AA contrast requirements
- [ ] All interactive elements have data-testid attributes
- [ ] Forms validate correctly with error messages
- [ ] Charts render correctly with sample data
- [ ] Mobile navigation works on touch devices
- [ ] Keyboard navigation works for all features
- [ ] Loading states display correctly
- [ ] Error states display correctly
- [ ] Currency formatting is correct (₹1,00,000)
- [ ] Date formatting is correct (DD/MM/YYYY)
- [ ] Responsive breakpoints work correctly
- [ ] Dark mode toggle works (if implemented)
- [ ] Animations are smooth and performant
- [ ] Images load with proper lazy loading
- [ ] API error handling works correctly

---

## Common Mistakes to Avoid

### ❌ Don't:
- Use dark purple, dark blue, dark pink gradients
- Mix multiple gradient directions in same section
- Use gradients on small UI elements
- Skip responsive font sizing
- Forget hover and focus states
- Use system-ui font family
- Center-align all text (disrupts reading flow)
- Apply universal transitions (breaks transforms)
- Use emoji icons (use FontAwesome or Lucide React)
- Ignore Indian numbering format
- Skip data-testid attributes
- Use generic test IDs like "button-1"

### ✅ Do:
- Keep gradients for hero sections only (max 20% viewport)
- Use solid colors for content and reading areas
- Maintain consistent spacing using the spacing system
- Test on mobile devices with touch interactions
- Include accessibility features (focus states, contrast)
- Use Inter font for body text, Space Grotesk for headings
- Use monospace font (JetBrains Mono) for financial data
- Format currency as ₹1,00,000 (Indian system)
- Add data-testid to all interactive elements
- Use semantic, descriptive test IDs
- Test keyboard navigation thoroughly
- Implement proper loading and error states

---

## Design Token Summary

```css
:root {
  /* Colors */
  --primary: #0C7EE8;
  --success: #10B981;
  --warning: #F59E0B;
  --error: #EF4444;
  --background: #FFFFFF;
  --surface: #F9FAFB;
  --text-primary: #111827;
  --text-secondary: #6B7280;
  --border: #E5E7EB;
  
  /* Typography */
  --font-primary: 'Inter', sans-serif;
  --font-heading: 'Space Grotesk', sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  
  /* Spacing */
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  
  /* Border Radius */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  
  /* Shadows */
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.08);
  --shadow-lg: 0 8px 24px rgba(0, 0, 0, 0.12);
  
  /* Transitions */
  --duration-fast: 150ms;
  --duration-normal: 250ms;
  --ease-out: cubic-bezier(0, 0, 0.2, 1);
}
```

---

## Final Notes

This design system is specifically crafted for **Tradeict Network**, a fintech investment platform targeting the Indian market. The design emphasizes:

1. **Trust & Professionalism**: Clean, modern aesthetic with primary blue (#0C7EE8)
2. **Mobile-First**: Optimized for mobile app with responsive web admin console
3. **Financial Clarity**: Clear hierarchy, monospace fonts for numbers, Indian formatting
4. **Accessibility**: WCAG AA compliant, keyboard navigation, screen reader support
5. **Performance**: Optimized animations, lazy loading, efficient rendering
6. **Testing**: Comprehensive data-testid attributes for automated testing

The main agent should follow these guidelines strictly to ensure a consistent, professional, and user-friendly fintech platform that builds trust with Indian investors.

---

**Design System Version:** 1.0  
**Last Updated:** 2024  
**Target Platform:** React (Web) + React Native (Mobile)  
**Design Tools:** Figma, Tailwind CSS, Shadcn/UI, Recharts

---

# General UI UX Design Guidelines

## Critical Rules

### Transition Rules
- You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms.
- Always add transitions for specific interactive elements like button, input excluding transforms
- Example: `transition: background 0.2s ease, color 0.2s ease;` ✓
- Example: `transition: all 0.2s ease;` ✗

### Text Alignment
- You must **not** center align the app container
- Do not add `.App { text-align: center; }` in the CSS file
- This disrupts the human natural reading flow of text
- Left-align body text, center-align only headings when appropriate

### Icon Usage
- NEVER use AI assistant Emoji characters like 🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons
- Always use **FontAwesome CDN** or **lucide-react** library (already installed in package.json)
- Use semantic, professional icons that match the fintech context

## Gradient Restrictions (Repeated for Emphasis)

### Prohibited Gradients
- NEVER use dark/saturated gradient combos (e.g., purple/pink, blue-500 to purple-600)
- Prohibited: blue-500 to purple-600, purple-500 to pink-500, green-500 to blue-500, red to pink
- NEVER let gradients cover more than 20% of the viewport
- NEVER apply gradients to text-heavy content or reading areas
- NEVER use gradients on small UI elements (<100px width)
- NEVER stack multiple gradient layers in the same viewport

### Enforcement Rule
**IF** gradient area exceeds 20% of viewport OR affects readability  
**THEN** use solid colors

### Allowed Gradient Usage
- Section backgrounds (not content backgrounds)
- Hero section header content (dark to light to dark color)
- Decorative overlays and accent elements only
- Hero section with 2-3 mild colors
- Gradients can be horizontal, vertical, or diagonal

### Color Guidance for AI/Voice Applications
- For AI chat, voice application, **do not use purple color**
- Use colors like light green, ocean blue, peach orange instead

## Spacing & Layout

### Spacing Philosophy
- Use 2-3x more spacing than feels comfortable
- Cramped designs look cheap
- Generous whitespace creates premium feel
- Follow the spacing system defined in design tokens

### Layout Principles
- Don't make generic centered layouts
- Avoid simplistic gradients and uniform styling
- Create visual interest through asymmetry and hierarchy
- Use grid systems for consistent alignment

## Micro-Interactions

### Animation Requirements
- Every interaction needs micro-animations
- Hover states for all interactive elements
- Smooth transitions between states
- Entrance animations for cards and sections
- Parallax effects for landing pages (if applicable)
- Loading animations for async operations

### Subtle Details
- Grain textures and noise overlays (subtle)
- Custom cursors (optional, for premium feel)
- Selection states with custom colors
- Loading animations that match brand
- Focus states that are clearly visible

## Visual Style

### Design Inference
- Before generating UI, infer the visual style from the problem statement
- Set global design tokens immediately (primary, secondary, background, foreground)
- Don't rely on library defaults
- Don't make background dark by default - understand the problem first

### Style Examples
- Playful/energetic → colorful scheme
- Monochrome/minimal → black-white/neutral scheme
- Fintech/professional → blue/green with white backgrounds
- Luxury → muted colors with gold accents

## Component Best Practices

### Component Reuse
- Prioritize using pre-existing components from `src/components/ui`
- Create new components that match existing style and conventions
- Examine existing components before creating new ones
- Maintain consistency across the application

### Component Library Priority
- Use Shadcn/UI as primary component library
- Import path: `./components/[component-name]`
- Do not use HTML-based components (dropdown, calendar, toast)
- Always use `/app/frontend/src/components/ui/` components

### Export Conventions
- Components MUST use named exports: `export const ComponentName = ...`
- Pages MUST use default exports: `export default function PageName() {...}`

### Toast Notifications
- Use `sonner` for toasts
- Sonner component located in `/app/src/components/ui/sonner.tsx`

## Visual Enhancements

### Texture & Depth
- Use 2-4 color gradients (where allowed)
- Subtle textures/noise overlays
- CSS-based noise to avoid flat visuals
- Shadows for depth and elevation
- Layering for visual hierarchy

### Calendar Components
- If calendar is required, always use Shadcn calendar
- Don't implement custom calendar from scratch
- Follow the design system for date pickers

## Design Philosophy

### Human-Made Feel
- Result should feel human-made, not AI-generated
- Visually appealing and conversion-focused
- Easy for AI agents to implement
- Good contrast and balanced font sizes
- Proper gradients with sufficient whitespace
- Thoughtful motion and hierarchy

### Avoid Overuse
- Don't overuse any single element
- Balance is key to polished design
- Variety in component types and layouts
- Consistent but not repetitive

## Accessibility (Repeated for Emphasis)

### Data-TestID Attributes
- All interactive elements MUST include `data-testid` attribute
- All key informational elements MUST include `data-testid` attribute
- Use kebab-case convention
- Define element's role, not appearance
- Example: `data-testid="login-form-submit-button"`
- Creates stable interface for tests
- Prevents tests from breaking due to style changes

### WCAG Compliance
- Meet WCAG AA standards minimum
- 4.5:1 contrast for normal text
- 3:1 contrast for large text
- Keyboard navigation for all interactive elements
- Screen reader support with semantic HTML
- Focus states clearly visible

## Mobile-First Design

### Responsive Approach
- Design must be mobile-first responsive
- Start with mobile (320px-640px)
- Scale to tablet (640px-1024px)
- Enhance for desktop (1024px+)
- Test on actual devices

### Touch Targets
- Minimum 44x44px for mobile touch targets
- Adequate spacing between interactive elements
- Easy to tap without mistakes
- Consider thumb zones on mobile

## Performance Considerations

### Optimization
- Lazy load images and heavy components
- Use React.memo for expensive components
- Implement virtual scrolling for large lists
- Code splitting for better load times
- Optimize bundle size

### Loading States
- Always show loading states
- Skeleton loaders for content
- Spinners for actions
- Progress bars for multi-step processes
- Never leave users wondering if something is happening

## Final Checklist

Before considering design complete:
- ✓ No universal transitions (`transition: all`)
- ✓ No center-aligned body text
- ✓ No emoji icons (use icon libraries)
- ✓ Gradients < 20% of viewport
- ✓ All interactive elements have data-testid
- ✓ WCAG AA contrast requirements met
- ✓ Mobile-first responsive design
- ✓ Micro-interactions on all interactive elements
- ✓ Loading and error states defined
- ✓ Generous spacing throughout
- ✓ Consistent component usage
- ✓ Proper font hierarchy
- ✓ Accessible keyboard navigation

---

**Remember:** These guidelines ensure a professional, accessible, and user-friendly fintech platform that builds trust with users and provides an excellent user experience across all devices.
