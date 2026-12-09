module retainer() {
    difference() {
        box_at(-4,4,-3.3,9,0,2.4);
        pin_at(0,0,cover_hole,-eps,2.4+eps);
    }
}
module stand() {
    // Side section, rearward-leaning cup. Solid side gusset, two open ends.
    difference() {
        rotate([90,0,90]) linear_extrude(68,center=true)
            polygon([[-25,0],[32,0],[32,3],[22,3],[14,23],[10.5,21.6],
                [17.6,4.5],[17.6-stand_slot,4.5],[17.6-stand_slot,10],
                [13.6-stand_slot,10],[13.6-stand_slot,3],[-25,3]]);
        // Open the left end around the USB cable and retain a continuous base.
        box_at(-35,usb_x+10,-26,33,2.4,25);
    }
}
module dummy() {
    // Thin perimeter and brace prove the full envelope with far less filament.
    difference() {
        round_box(cell_size[1],cell_size[0],2.6,0,cell_size[2]);
        for(y=[-21.25,21.25])
            translate([0,y,0]) round_box(cell_size[1]-3.2,39,1.6,-eps,cell_size[2]+eps);
        translate([0,0,cell_size[2]-0.64]) linear_extrude(0.7)
            text("INERT DUMMY",size=4.2,halign="center",valign="center",font="DejaVu Sans:style=Bold");
    }
}
module screen_coupon() {
    // Two perpendicular edge datums and one locating pad on a small bezel corner.
    intersection() {
        union() { front(); }
        translate([-43.5,38,0])
            union() {
                box_at(-5,9,-7,-3.5,0,3.55);
                box_at(-5,-0.5,-7,4.5,0,3.55);
                box_at(-5,9,0,4.5,0,3.55);
            }
    }
}
module usb_coupon() {
    intersection() {
        front();
        box_at(usb_x-13,usb_x+13,-54,-41.88,0,20);
    }
}
module fastener_coupon() {
    difference() {
        box_at(-14,14,-4,4,0,6);
        for(i=[0:3]) pin_at(-9+i*6,0,1.95+i*0.15,0.7,6+eps);
    }
}
module cover_coupon() {
    // A flat pair of separate pieces at known print-bed spacing.
    if (coupon=="tongue") {
        difference() {
            box_at(-9,9,-4,4,0,4);
            box_at(-9-eps,9+eps,-1.15,1.15,1.8,4+eps);
        }
    } else {
        union() {
            box_at(-9,9,-3,3,0,1.6);
            box_at(-8,8,-0.8,0.8,1.6-eps,3.35);
        }
    }
}
module battery_coupon() {
    // Full 65 × 95 pocket perimeter, shortened to a 4 mm high slip gauge.
    translate([-tray_center_x,0,0]) intersection() {
        tray();
        difference() {
            box_at(-100,100,-100,100,0,4);
            translate([tray_center_x,0,0])
                round_box(cell_pocket[0]-1.4,cell_pocket[1]-1.4,2.4,-eps,4+eps);
        }
    }
}
