<?php
/**
 * Plugin Name: Perspective Beyond | Atlas navigation
 * Description: Renders the matching Atlas menu via [perspective_beyond] or a selected theme menu location.
 * Version: 1.0.0
 */
defined('ABSPATH') || exit;
function pb_atlas_items() {
    $host = preg_replace('/^www\\./', '', strtolower((string) wp_parse_url(home_url('/'), PHP_URL_HOST)));
    $path = __DIR__ . '/menus.json';
    if (!is_readable($path)) return '';
    $menus = json_decode(file_get_contents($path), true);
    if (!isset($menus[$host])) return '';
    $html = '';
    foreach ($menus[$host] as $entry) {
        $html .= '<li class="menu-item pb-atlas-link"><a href="' . esc_url($entry['url']) . '">' . esc_html($entry['label']) . '</a></li>';
    }
    return $html;
}
add_shortcode('perspective_beyond', function () {
    $items = pb_atlas_items();
    return $items ? '<nav aria-label="Atlas"><ul>' . $items . '</ul></nav>' : '';
});
add_filter('wp_nav_menu_items', function ($items, $args) {
    $target = apply_filters('pb_atlas_menu_location', '');
    if (!$target || ($args->theme_location ?? '') !== $target || strpos($items, 'pb-atlas-link') !== false) return $items;
    $extra = pb_atlas_items();
    return $extra ? $items . '<li class="menu-item menu-item-has-children"><details><summary>Atlas</summary><ul class="pb-atlas-menu">' . $extra . '</ul></details></li>' : $items;
}, 10, 2);
