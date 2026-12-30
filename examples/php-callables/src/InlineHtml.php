<?php
$html_fn = 'shop_total';
?>
<script>
$html_fn();
</script>
<?php
function after_html(): void {
    $html_fn = 'shop_total';
    $html_fn();
}
