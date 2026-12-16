<?php
// Render a recipe's blocks (designedSection, logoStrip) to static HTML with the repo's Twig designs.
// php render.php <repo> <recipe.json> <imgmap.json|-> > out.html
require getenv('TWIG_AUTOLOAD') ?: '/tmp/tw/vendor/autoload.php';   // composer require twig/twig:^3 in that folder
[$_, $repo, $recipe, $mapf] = $argv;
$r = json_decode(file_get_contents($recipe), true);
$map = $mapf !== '-' ? json_decode(file_get_contents($mapf), true) : [];
$img = function ($src) use ($repo, $map) {
  $src = is_array($src) ? $src['src'] : $src;
  if (isset($map[$src])) return $map[$src];
  if (preg_match('#^https?://#', $src)) return $src;
  $p = "$repo/$src"; $ext = pathinfo($p, PATHINFO_EXTENSION);
  return 'data:' . ($ext === 'svg' ? 'image/svg+xml' : "image/$ext") . ';base64,' . base64_encode(file_get_contents($p));
};
$pos = fn($i) => is_array($i) && isset($i['focus']) ? $i['focus'] : '50% 50%';
$tw = new \Twig\Environment(new \Twig\Loader\FilesystemLoader("$repo/templates"), ['autoescape' => 'html', 'strict_variables' => false]);
$out = '';
foreach ($r['blocks'] as $n => $b) {
  $id = isset($b['menuLabel']) ? strtolower(trim(preg_replace('/[^a-z0-9]+/i', '-', $b['menuLabel']), '-')) : 'b' . ($n + 1);
  if ($b['type'] === 'designedSection') {
    $t = array_map(fn($x) => $x['text'] ?? '', $b['texts'] ?? []);
    $l = array_map(fn($x) => $x['url'] ?? '#', $b['links'] ?? []);
    $ims = $b['images'] ?? [];
    $out .= $tw->render("_designs/{$b['design']}.twig", ['t' => $t, 'l' => $l, 'img' => array_map($img, $ims), 'pos' => array_map($pos, $ims), 'id' => $id]) . "\n";
  } elseif ($b['type'] === 'logoStrip') {
    $h = $b['heading'] ?? '';
    $out .= '<section class="sec logos" id="' . $id . '"' . ($h ? " aria-labelledby=\"$id-h\"" : '') . '>' . ($h ? "<h2 id=\"$id-h\">" . htmlspecialchars($h) . '</h2>' : '') . '<ul>';
    foreach ($b['logos'] as $lg) $out .= '<li><img src="' . $img($lg) . '" alt="' . htmlspecialchars(is_array($lg) ? ($lg['alt'] ?? '') : '') . '" loading="lazy"></li>';
    $out .= "</ul></section>\n";
  } else fwrite(STDERR, "skip block {$b['type']}\n");
}
echo $out;
