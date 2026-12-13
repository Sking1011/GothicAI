# Original design intent: {title}

Asset `{asset}`. Sources include original frames {captures}, geometry and UV measurements {measurement}. Do not feed original frames to the generator. You may supply the original texture, in which case the asset is a derivative.

## Setting

- Who lives here, what they do, how long the house has stood and how wealthy the residents are. Use the user's words, the game and the city style guide.
- Describe concretely what the player sees and feels when walking past.

## Main feature

- Identify the feature, for example a large leaded window with a wide plank surround.
- Measure its share of wall width, height above the floor and count using geometry and frames. Cite the source for each number.
- Explain what the player can make out from gameplay distance.

## Silhouette and proportions

- Footprint dimensions, heights and roof pitch.
- Measured post lean, ridge sag, skewed openings and roof overhang.

## Original features by intent and constraints

| Feature | Classification | Action |
|---|---|---|
| Blurred plank, low texel density | Constraint | Render it sharply |
| Crooked walls and sagging | Intent | Preserve the measured values |
| Dark tone, dampness | Both | Preserve the tone and remove only compression noise |

## Ambiguities resolved by our own design

- Describe what is blurry or hidden in the original and how we handle it.

## Contrasts to preserve

- For example, poor but lively, crooked but sturdy.

## District rules

- Link to the city style guide and the user’s comments about the district. State which buildings each rule covers.

## Preservation checklist

Give the reviewer one yes/no question per item. Use symmetrical wording for a blind pair, such as “Do images 1 and 2 match in …?” Check a child item only if the answer to its parent is yes.

1. Do images 1 and 2 show the same type and number of main features?
   1a. Does the main feature occupy the same share of wall width within ±25%? Give both values.
2. Are post lean and ridge sag the same in images 1 and 2? If they differ, which is straighter?
3. Are moss and streaks in the same locations (base, gaps, shade) and present in roughly equal amounts in images 1 and 2? Which has less if they differ?
4. Does daytime tone match within the measured limits?
5. …

## Properties of our frame

List properties our image must have regardless of the original, such as recognizable material and no noise pattern. The reviewer checks each image separately. A failure in the original does not count against us if we improved it.

P1. …

## Deviations

None.

Record each deviation on one line with the change, reason, approval date and the user's exact words.
