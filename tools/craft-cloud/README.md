# Custom-HTML pages for the Craft Cloud site (launch stopgap)

Craig's new Craft site has its own field layout (an "HTML block" in the page builder, among others), not the block
library in JTlonghornEcov/ecoveritas-website. Until those blocks are deployed (agreed for the new year), each new-style
page goes in as one self-contained HTML block, rendered from the same recipe and Twig designs:

1. `php render.php <ecoveritas-website repo> <recipe.json> <image map.json|-> > body.html`
   renders the recipe's designed sections and logo strip. Images are inlined as data URIs unless the map gives a
   URL for the recipe's `src` (use staging asset URLs once uploaded).
2. `python3 -I assemble.py <repo> <slug> body.html snippet.html` adds the shared design CSS and the page's CSS,
   rescoped from `body.pg-<slug>` to a `.evx-<slug>` wrapper, plus the icon sprite. Refuses any JavaScript.
3. `python3 -I preview.py snippet.html preview.html` wraps it in a bare page for screenshots.

The snippet is then saved into the entry as a draft; publishing stays with James.
