// SlabController.js: Code Vault slab for Snapchat Lens Studio
//
// Put this script on the "SlabPivot" object (the object you attached to the hand).
// Drag your slab objects into "Slabs" (one per card) and the hand's Object Tracking
// component into "Hand Tracking".
//
//  - Tap the screen to switch to the next slab in your vault.
//  - Make the flip gesture (a fist, by default) to spin the slab over to its back.
//    Make it again to spin it back to the front.
//
// It only rotates each slab inside the pivot, so the hand tracking keeps moving
// the pivot itself. Set the slab's resting angle on the pivot, not on the slabs.

//@input SceneObject[] slabs {"label":"Slabs (one per card)"}
//@input Component.ObjectTracking handTracking {"label":"Hand Tracking"}
//@input string flipGesture = "close" {"label":"Flip gesture", "widget":"combobox", "values":[{"label":"Fist", "value":"close"}, {"label":"Open hand", "value":"open"}, {"label":"Thumb", "value":"thumb"}, {"label":"Victory", "value":"victory"}, {"label":"Horns", "value":"horns"}, {"label":"Index finger", "value":"index_finger"}]}
//@input float flipSpeed = 7.0 {"label":"Flip speed"}
//@input bool tapToSwitch = true {"label":"Tap to switch slab"}

var current = 0;
var flipped = false;
var angle = 0;      // degrees, animated
var target = 0;     // degrees
var lastFlip = -10;

function showSlab(index) {
    for (var i = 0; i < script.slabs.length; i++) {
        if (script.slabs[i]) {
            script.slabs[i].enabled = (i === index);
        }
    }
}

function flip() {
    var now = getTime();
    if (now - lastFlip < 0.6) { return; }   // ignore repeats while the gesture is held
    lastFlip = now;
    flipped = !flipped;
    target += 180;
}

showSlab(current);

if (script.tapToSwitch) {
    script.createEvent("TapEvent").bind(function () {
        if (!script.slabs.length) { return; }
        current = (current + 1) % script.slabs.length;
        showSlab(current);
    });
}

if (script.handTracking) {
    // Lens Studio's hand tracking reports built-in gestures by name (see the README if yours differ)
    script.handTracking.registerDescriptorStart(script.flipGesture, flip);
}

script.createEvent("UpdateEvent").bind(function () {
    var dt = getDeltaTime();
    angle += (target - angle) * Math.min(1, dt * script.flipSpeed);
    var slab = script.slabs[current];
    if (!slab) { return; }
    var rot = quat.fromEulerAngles(0, angle * Math.PI / 180, 0);
    slab.getTransform().setLocalRotation(rot);
});
