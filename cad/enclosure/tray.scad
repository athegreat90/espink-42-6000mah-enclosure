// The tray is the solder-joint barrier. Stops bear against the lid outside the pouch.
module tray() {
    outer_w=cell_pocket[0]+2*tray_wall;
    outer_h=cell_pocket[1]+2*tray_wall;
    h=tray_floor+tray_lip_height;
    difference() {
        translate([tray_center_x,0,0]) difference() {
            round_box(outer_w,outer_h,4.2,0,h);
            hull() {
                round_box(cell_pocket[0]-1.1,cell_pocket[1]-1.1,2.1,tray_floor,tray_floor+eps);
                round_box(cell_pocket[0],cell_pocket[1],2.65,tray_floor+0.55,tray_floor+0.55+eps);
            }
            round_box(cell_pocket[0],cell_pocket[1],2.65,tray_floor+0.55,h+eps);
            hull() {
                round_box(cell_pocket[0],cell_pocket[1],2.65,h-0.45,h-0.45+eps);
                round_box(cell_pocket[0]+0.8,cell_pocket[1]+0.8,3.05,h,h+eps);
            }
        }
        // Opposed finger scallops leave the entire floor intact.
        for (y=[-1,1])
            translate([tray_center_x,y*outer_h/2,0])
                round_box(tray_finger_width,6,2.8,tray_floor+2,h+eps);
        // Lead exits to the left. The round slot ends above the insulating floor.
        translate([tray_center_x-outer_w/2,-13,0])
            round_box(7,11,3,tray_floor+0.9,h+eps);
        for (x=[-fastener_xy[0],fastener_xy[0]],y=[-fastener_xy[1],fastener_xy[1]])
            pin_at(x,y,2*(boss_radius+cover_gap),-eps,h+eps);
    }
}
