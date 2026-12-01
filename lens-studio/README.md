# Code Vault slab, Snapchat Lens Studio kit

This kit lets you build a Snapchat lens that puts your Code Vault slabs in your hand. Snapchat's
hand tracking is much steadier than a web page's, and friends can open the lens straight in Snapchat.

You build it once in **Lens Studio**, Snap's free desktop app for Mac and Windows, and then
publish it to Snapchat.

## What's in the kit

| Folder / file | What it is |
|---|---|
| `models/*.obj` + `.mtl` | A 3D slab for each card in your vault, at real size (about 9 × 15.2 × 0.65 cm). The front scan is on the front face and the back scan is on the back face. |
| `textures/*-front.jpg`, `*-back.jpg` | The slab scans, front and back. |
| `textures/*-foil-mask.png` | Foil maps: white where the holo foil goes (the background), black where it doesn't (the Pokémon, the text, the slab). |
| `SlabController.js` | Tap to switch slabs, and make a hand gesture to flip the slab over. |

Your slabs: Dark Charizard, Charizard "Disco" test print, Charizard e-Card promo, Typhlosion 1st Edition,
Rayquaza EX.

## 1. Get the kit onto your computer

On your computer, go to https://github.com/generalfeelinggroupbitter/code-vault-ar, tap
**Code → Download ZIP**, and unzip it. Everything you need is in the `lens-studio` folder.

## 2. Install Lens Studio

Download Lens Studio from Snap's website, ar.snap.com/lens-studio, install it, and sign in with
your Snapchat account.

## 3. Start a hand-tracking lens

1. Create a new, empty project.
2. Open the **Asset Library** and add the **Hand Segmentation 3D** asset. It includes an
   **Attach To Hand In 3D** object: anything you place inside it follows your hand in 3D.
   - You can use any hand-tracking object that lets you pin 3D content to the hand instead,
     such as **Pin To Mesh** on the hand mesh.
3. Inside **Attach To Hand In 3D**, create an empty object and name it **SlabPivot**.

## 4. Add your slabs

1. Drag the files from `lens-studio/models` and `lens-studio/textures` into the **Asset Browser**.
2. Drag each slab model into the scene so that it sits **inside SlabPivot**. You'll end up with five children.
3. Give each slab its scans:
   - Create a material for its front (an **Unlit** material keeps the scan's true colours) and set its
     texture to `<slab>-front.jpg`.
   - Create one for its back with `<slab>-back.jpg`.
   - Assign these to the model's `front` and `back` parts. The `edge` part can use a pale, see-through material,
     like a clear slab case.
4. Position the slab against the hand the way you hold the real one. Select **SlabPivot** (not the slabs)
   and move or rotate it so the slab stands upright along your knuckles, with its face towards your thumb.
   Lens Studio's preview lets you test with a hand video. You can record your own hand holding a slab
   and use it as the preview.

## 5. Add the controls

1. Drag `SlabController.js` into the Asset Browser, then onto **SlabPivot**.
2. In the Inspector:
   - **Slabs**: add your five slab objects.
   - **Hand Tracking**: drag in the object that has the hand's **Object Tracking** component.
   - **Flip gesture**: choose which gesture flips the slab. **Fist** is the default: close your hand
     quickly to flip.
3. In the finished lens, tap the screen to switch slabs, and make the gesture to flip.

> Gesture names: the script uses Lens Studio's built-in hand gesture names (`open`, `close`, `thumb`,
> `victory`, `horns`, `index_finger`). If your Lens Studio version uses different names, check its
> **Hand Gestures** guide and type the name into **Flip gesture**.

## 6. Optional: holo foil

To make the foil shimmer like it does in Code Vault, give each front a material that mixes a rainbow
(iridescent) colour over the scan, driven by the viewing angle, and use that slab's
`*-foil-mask.png` as the mask. The rainbow then only shows on the background, never on the Pokémon.
Lens Studio's Material Editor and Asset Library have holographic and iridescent examples you can start from.

## 7. Try it and share it

1. Click **Preview Lens** / **Send to Snapchat** to test it on your phone.
2. When you're happy with it, **Publish** the lens. You'll get a link and a Snapcode you can send to friends.

I couldn't open Lens Studio while making this kit, so menu names may differ slightly in your version.
If you get stuck, send me a screenshot.
