// Print the rear exterior face down. In assembly the part is flipped about X.
module cover() {
    difference() {
        union() {
            round_box(outside[0],outside[1],corner_radius,0,cover_thickness);
            for (s=[-1,1],y=[-30,30])
                translate([s*(outside[0]/2-wall-cover_gap-0.8),y,0])
                    box_at(-0.8,0.8,-7,7,cover_thickness-eps,cover_thickness+cover_tongue_z);
            for (s=[-1,1],x=[-32,17])
                translate([x,s*(outside[1]/2-wall-cover_gap-0.8),0])
                    box_at(-8,8,-0.8,0.8,cover_thickness-eps,cover_thickness+cover_tongue_z);
        }
        for (x=[-fastener_xy[0],fastener_xy[0]],y=[-fastener_xy[1],fastener_xy[1]])
            pin_at(x,y,cover_hole,-eps,cover_thickness+eps);
    }
}
