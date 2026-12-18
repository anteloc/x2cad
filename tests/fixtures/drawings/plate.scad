// 100 x 60 mm mounting plate. Dimensions are measured about the shaft center.
$fn = 48;
difference() {
    hull()
        for (x = [-42, 42], y = [-22, 22])
            translate([x, y]) circle(r = 8);
    for (x = [-42, 42], y = [-22, 22])
        translate([x, y]) circle(d = 6);
    for (x = [-35, 35])
        hull()
            for (y = [-8, 8])
                translate([x, y]) circle(d = 7);
    circle(d = 26);
    for (angle = [0 : 60 : 300])
        rotate(angle) translate([20, 0]) circle(d = 4);
}
