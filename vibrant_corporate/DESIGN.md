---
name: Vibrant Corporate
colors:
  surface: '#fbf8ff'
  surface-dim: '#d9d9e6'
  surface-bright: '#fbf8ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f3f2ff'
  surface-container: '#ededfa'
  surface-container-high: '#e7e7f4'
  surface-container-highest: '#e2e1ef'
  on-surface: '#191b24'
  on-surface-variant: '#434656'
  inverse-surface: '#2e303a'
  inverse-on-surface: '#f0effd'
  outline: '#747688'
  outline-variant: '#c4c5d9'
  surface-tint: '#104af0'
  primary: '#0040df'
  on-primary: '#ffffff'
  primary-container: '#2d5bff'
  on-primary-container: '#efefff'
  inverse-primary: '#b8c3ff'
  secondary: '#a33800'
  on-secondary: '#ffffff'
  secondary-container: '#cd4800'
  on-secondary-container: '#fffbff'
  tertiary: '#6e0de0'
  on-tertiary: '#ffffff'
  tertiary-container: '#873cf9'
  on-tertiary-container: '#f6ecff'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#dde1ff'
  primary-fixed-dim: '#b8c3ff'
  on-primary-fixed: '#001355'
  on-primary-fixed-variant: '#0035bd'
  secondary-fixed: '#ffdbce'
  secondary-fixed-dim: '#ffb59a'
  on-secondary-fixed: '#370e00'
  on-secondary-fixed-variant: '#802a00'
  tertiary-fixed: '#ebdcff'
  tertiary-fixed-dim: '#d4bbff'
  on-tertiary-fixed: '#270058'
  on-tertiary-fixed-variant: '#5d00c2'
  background: '#fbf8ff'
  on-background: '#191b24'
  surface-variant: '#e2e1ef'
typography:
  display-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 48px
    fontWeight: '800'
    lineHeight: '1.1'
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 32px
    fontWeight: '700'
    lineHeight: '1.2'
    letterSpacing: -0.01em
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 24px
    fontWeight: '700'
    lineHeight: '1.3'
  body-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.5'
  label-bold:
    fontFamily: Plus Jakarta Sans
    fontSize: 14px
    fontWeight: '700'
    lineHeight: '1.2'
    letterSpacing: 0.05em
  button:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '600'
    lineHeight: '1'
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 8px
  xs: 4px
  sm: 12px
  md: 24px
  lg: 48px
  xl: 80px
  container-max: 1280px
  gutter: 24px
---

## Brand & Style

This design system strikes a sophisticated balance between corporate reliability and high-energy modernism. It is designed for forward-thinking enterprises that want to appear approachable without sacrificing authority. The aesthetic is a hybrid of **Corporate Modern** and **High-Contrast Bold**, utilizing expansive whitespace to let vibrant accent colors breathe. 

The emotional response should be one of "structured playfulness"—the UI feels safe and logical due to its grid-based precision, but the generous curves and vivid palette spark creativity and engagement. It is optimized for SaaS platforms, fintech, and modern collaborative tools that value clarity and a distinct brand voice.

## Colors

The color strategy uses a "neutral canvas with electric accents" approach. The background remains a pristine white or very light gray to ensure maximum accessibility and a clean professional feel. 

- **Primary (Electric Blue):** Used for core actions and primary branding.
- **Secondary (Vivid Orange):** Reserved for highlights, notifications, or call-to-action accents that require immediate attention.
- **Tertiary (Deep Purple):** Used for secondary interactions or to differentiate sophisticated feature sets.
- **Success (Mint Green):** A bright, high-visibility green for positive states and confirmations.

Interactive states should leverage high-contrast shifts; for example, hovering over a primary blue element should deepen the saturation rather than fading it, maintaining the "bold" spirit of the system.

## Typography

**Plus Jakarta Sans** is the sole typeface for this design system, chosen for its modern, geometric construction and friendly, open counters. 

The hierarchy is defined by dramatic scale shifts and heavy weights for headings. Display and Headline styles should always be bold or extra-bold to ground the "playful" elements with a sense of "corporate" strength. Body text remains spacious with a 1.5–1.6 line-height ratio to ensure readability against the high-contrast accents. Label styles use uppercase and slightly increased letter spacing to provide a structural, "meta-data" feel that differentiates functional UI text from content.

## Layout & Spacing

The layout philosophy follows a **Fixed-Fluid Hybrid** model. Content is housed within a 1280px max-width container, centered on the screen, while internal components utilize a fluid 12-column grid.

Spacing is generous to promote "visual breathing room." A strict 8px base unit is used, but for major layout sections, the `lg` (48px) and `xl` (80px) units are preferred to create the "modern, high-end" feel. Gutters are kept wide (24px) to ensure that the large border radii of adjacent cards do not feel cramped or cluttered.

## Elevation & Depth

This design system uses **Ambient Shadows** to create a soft, sophisticated sense of layering. Shadows are never harsh or black; instead, they use a very low-opacity tint of the primary color or a deep neutral (e.g., `rgba(45, 91, 255, 0.08)`).

Depth is communicated through two primary levels:
1.  **Level 0 (Flat):** The main background surface.
2.  **Level 1 (Raised):** Cards and inputs. These use a 16px to 24px blur radius with a subtle vertical offset (4px-8px) to appear as if they are floating just above the surface.
3.  **Level 2 (Interaction):** On hover, cards should subtly lift (shadow expands and offset increases) to provide tactile feedback.

This approach avoids the "heavy" look of traditional corporate software, opting instead for a weightless, cloud-like depth.

## Shapes

The shape language is the primary driver of the "playful" twist. The design system utilizes **large, sweeping border radii** to soften the professional layout.

-   **Standard Elements (Buttons, Inputs):** Use a minimum of 16px radius.
-   **Containers (Cards, Modals):** Use a 24px radius (`rounded-xl` in this system).
-   **Selection Indicators:** Small indicators (like checkboxes) use a slightly reduced 6px radius to maintain clarity at small scales, but should never be fully square.

This "hyper-rounded" approach removes the aggressive corners typical of corporate tools, making the software feel more like a lifestyle application.

## Components

-   **Buttons:** Must have high-visibility states. Primary buttons use the Electric Blue background with white text. On hover, the button should scale slightly (1.02x) and the shadow should deepen.
-   **Input Fields:** Use a 16px radius and a light gray border. On focus, the border should thicken and change to Electric Blue, accompanied by a soft blue outer glow (spread).
-   **Cards:** These are the workhorses of the system. They feature a 24px radius, white background, and the Level 1 Ambient Shadow. Padding inside cards should be at least 32px to match the generous external spacing.
-   **Chips/Badges:** Pill-shaped (fully rounded) with high-saturation backgrounds (Mint Green or Deep Purple) and high-contrast text. Use these for status and tagging.
-   **Interactive Lists:** List items should have a 16px radius hover state that appears as a light gray or very pale blue background, ensuring the user always knows their focus point.
-   **Progress Bars:** Use a 12px height with fully rounded ends. Use the Secondary (Vivid Orange) for the fill color to make progress feel energetic and urgent.