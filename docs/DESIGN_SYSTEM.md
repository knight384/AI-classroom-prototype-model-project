# Classroom design system

The authenticated learning workspace uses shared CSS variables and Tailwind utilities. The navigation connects Dashboard, Classroom and Account. Dashboard reads the reviewed catalog and the five latest owned lessons. Classroom contains the catalog and a reading route for each lesson.

| Element | Implementation |
| --- | --- |
| Color | Cool neutral canvas and surfaces, red primary actions, indigo informational accents, and semantic warning and success values. Status chips always include text. |
| Type | System sans serif with prominent page titles and readable long-form line spacing. |
| Space and shape | Tailwind spacing multiples, rounded controls, one shared surface radius, subtle borders and shadows. |
| Controls | Shared action, control and field classes, focus-visible outline, minimum 44 px height, labeled search and theme inputs. |
| Theme | System preference by default. The allowlisted classroom-theme cookie persists the explicit choice and the server initializes the root before hydration. |
| Motion | Short control transitions and loading animation. Reduced-motion mode disables animations and transitions. |
| Layout | Mobile-first single column with a native modal drawer. At 64 rem a sidebar appears and can collapse. Lessons use a centered reading column. |

## Classroom components

`WorkspaceShell` owns layout and navigation. `StudyHome` uses generated topic and history contracts through the same-origin client. `LessonReader` polls with cancellation, presents real server states and exposes retry only when the contract permits it. State components provide consistent loading, empty, error and status treatments. The authenticated account page uses the same shell and retains existing sign-out behavior.

Teacher uses a red star, Classmate an indigo circle, Quiz Master a question mark, and Tracker a green check. Each role retains a visible label. The role treatments describe authored content and feedback. Activity comes from aggregate server state.

Generated content renders as React text nodes. The small block renderer recognizes simple headings, lists and fenced code. Formulas and pipe tables remain readable text. HTML, links, images, SVG and scripts in generated text stay inert. Full Markdown, TeX typesetting and rich content require a separate renderer review.

The manual verification target is WCAG 2.2 AA. Keyboard and focus tests and representative viewports cover high-use paths. Full assistive technology and exhaustive accessibility validation remain open.

## Phase 3E assessment experience

The assessment reuses the classroom cards, role labels, form controls, theme tokens and safe text renderer. Native radios and dialog provide keyboard navigation and focus restoration. Answered indicators and result labels pair text with color.
