eps = 0.02;
$fn = 48;

module round2(w, h, r) {
    offset(r=r) square([w-2*r,h-2*r],center=true);
}

module round_box(w,h,r,z0,z1) {
    translate([0,0,z0]) linear_extrude(z1-z0) round2(w,h,r);
}

module box_at(x0,x1,y0,y1,z0,z1) {
    translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);
}

module pin_at(x,y,d,z0,z1) {
    translate([x,y,z0]) cylinder(d=d,h=z1-z0);
}

// A 45-degree roof reduces the unsupported span of lateral openings.
module along_y(x,y,z,depth) {
    translate([x,y,z]) rotate([90,0,0]) linear_extrude(depth,center=true) children();
}
module along_x(x,y,z,depth) {
    translate([x,y,z]) rotate([90,0,90]) linear_extrude(depth,center=true) children();
}
module tear(r) {
    union() {
        circle(r=r);
        polygon([[-r/sqrt(2),r/sqrt(2)],[0,r*sqrt(2)],[r/sqrt(2),r/sqrt(2)]]);
    }
}
module roof(w,bottom,shoulder) {
    half=w/2;
    polygon([[-half,bottom],[half,bottom],[half,shoulder],[1.2,shoulder+half-1.2],
        [-1.2,shoulder+half-1.2],[-half,shoulder]]);
}
