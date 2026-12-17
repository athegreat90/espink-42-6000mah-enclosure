module usb_cut() {
    along_y(usb_x,-49,0,21) roof(usb_cut_width,usb_cut_bottom,usb_cut_shoulder);
}
module vent_cuts() {
    for(i=[-1.5:1:1.5])
        along_y(sensor_xy[0]+i*vent_pitch,-52,vent_z,15) tear(vent_radius);
    for(i=[-1:1])
        along_x(54,sensor_xy[1]+i*vent_pitch,vent_z,7) tear(vent_radius);
}
module control_cuts() {
    for(y=left_button_y)
        along_x(-53,y,5,21) tear(2.15);
    along_x(-53,switch_y,5,19) tear(2.35);
    along_y(reset_x,-50,5,17) tear(1.65);
}
module aperture() {
    translate([0,aperture_center_xy[1],0]) {
        // Preserve the measured face and throat with the original 0.5 mm taper.
        hull() {
            box_at(-aperture_face[0]/2,aperture_face[0]/2,
                -aperture_face[1]/2,aperture_face[1]/2,-eps,0);
            box_at(-aperture_throat[0]/2,aperture_throat[0]/2,
                -aperture_throat[1]/2,aperture_throat[1]/2,0.5,0.5+eps);
        }
        box_at(-aperture_throat[0]/2,aperture_throat[0]/2,
            -aperture_throat[1]/2,aperture_throat[1]/2,0.5,face_thickness+eps);
    }
}
module glass_locator() {
    // Independent locating pads surround the glass. The flex-side corridor is open.
    for (x=[-1,1],y=[-23,26])
        translate([x*47,y,0]) box_at(-0.9,0.9,-6,6,face_thickness-eps,3.4);
    translate([0,41.25,0]) box_at(-24,24,-0.5,0.5,face_thickness-eps,3.4);
}
module retainer_bosses() {
    for (side=[0,1],x=original_detent_x[side]) {
        y=(side==0?-1:1)*retainer_y;
        pin_at(x,y,6,face_thickness-eps,retainer_seat_z);
    }
}
module docking_shelves() {
    for (x=[-7,21,45.7],side=[-1,1])
        translate([x,side*50,0]) box_at(-4.5,4.5,-2.8,2.8,face_thickness-eps,tray_seat_z);
}
module cover_bosses() {
    for (x=[-fastener_xy[0],fastener_xy[0]], y=[-fastener_xy[1],fastener_xy[1]])
        pin_at(x,y,2*boss_radius,face_thickness-eps,depth_front);
}
module front() {
    difference() {
        union() {
            difference() {
                round_box(outside[0],outside[1],corner_radius,0,depth_front);
                round_box(outside[0]-2*wall,outside[1]-2*wall,corner_radius-wall,
                    face_thickness,depth_front+eps);
            }
            cover_bosses();
            retainer_bosses();
            docking_shelves();
            glass_locator();
        }
        aperture();
        usb_cut();
        control_cuts();
        vent_cuts();
        for (x=[-fastener_xy[0],fastener_xy[0]],y=[-fastener_xy[1],fastener_xy[1]])
            pin_at(x,y,pilot_diameter,depth_front-pilot_depth,depth_front+eps);
        for (side=[0,1],x=original_detent_x[side])
            pin_at(x,(side==0?-1:1)*retainer_y,pilot_diameter,0.65,retainer_seat_z+eps);
    }
}
