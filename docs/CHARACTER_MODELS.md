# Character models

## Automatic test character

If no custom model is present, Lumi generates a lightweight procedural avatar in the 3D viewport. It is intended to verify camera framing, rendering, expression changes and speaking animation while a finished model is not yet available.

## Install a VRM character

1. Obtain a VRM model that you are permitted to use.
2. Make sure the file is a valid VRM 0.x or VRM 1.0 model.
3. Rename the file to character.vrm.
4. Place it in lumi/assets/characters/custom/.
5. Restart Lumi.

The expected path is:

~~~text
lumi/
└── assets/
    └── characters/
        └── custom/
            └── character.vrm
~~~

The project does not include a third-party character model. Users are responsible for complying with the model creator's license.

## Expressions and lip sync

The shared character API exposes semantic emotions: neutral, happy, sad, angry, surprised and thinking. VRM models may not implement every expression. Lumi applies a best-effort mapping to VRM expression presets and keeps the application functional when a preset is absent.

Speaking animation uses VRM's aa mouth preset when available. The procedural test avatar uses a simple animated mouth scale. This is visual lip-sync approximation, not phoneme-accurate facial animation.
