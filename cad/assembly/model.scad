include <parameters.scad>
include <../enclosure/common.scad>
include <../enclosure/front.scad>
include <../enclosure/rear.scad>
include <../enclosure/tray.scad>
include <../accessories/fixtures.scad>

part = "front";
coupon = "tongue";
if (part=="front") front();
else if (part=="cover") cover();
else if (part=="tray") tray();
else if (part=="stand") stand();
else if (part=="retainer") retainer();
else if (part=="dummy") dummy();
else if (part=="screen_coupon") screen_coupon();
else if (part=="usb_coupon") usb_coupon();
else if (part=="fastener_coupon") fastener_coupon();
else if (part=="cover_coupon") cover_coupon();
else if (part=="battery_coupon") battery_coupon();
else assert(false,"Unknown part");
