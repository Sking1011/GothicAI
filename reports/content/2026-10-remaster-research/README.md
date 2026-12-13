>  2026-10-21 Research at User Request: How to Direct Claude (Opus 5.5) as Game Designer and Art Director. Researchers' notes — [research_notes/Claude game-designer/](../../../research_notes/Claude%20в%20роли%20геймдизайнера/). It's based on his findings [pipeline](../../../docs/remaster-pipeline.md).

# Claude keeps someone else's plan only under checks

Those who Claude (Opus 4.x, 5, 5.5 and Claude Code) are good game designers art director and technical artist it is not based on the role in the prompt and not on the request "be stricter", but on the fact that the idea is taken from the model’s head into files and steps that can be verified one of the main design documents with principles-testing and anti-principles, the choice of a person from several options before assembly, the rule of "disagreement - in one phrase work as requested, a"separate reviewer in pure context with a list of what is considered a find, code measurements and a person as the final judge of taste. Anthropic it directly documents all of our failures: Opus 5 expands the task and replaces it with its understanding, Opus 5.5 slides into default styles and the "don't do it in a template" request just changes one template to another, Claude evaluates its work too gently, and any number that becomes a test, the agent adjusts. The experience of remakes says the same from the craft: they praise the teams that have locked the layout, proportions, silhouettes darkness and palette and spent a new budget on execution, and players forgive more details, but not a different mood and not a different form. Therefore, the goal of "the same Gothic, only better done" cannot be trusted with the taste of the model: the window of the hut has decreased and the hut has straightened out not in intent it's because "careful and simple" is the statistical center of her ideas about the medieval house. We need to adopt five measures: the original design list with the atomic save list and the "Retreat: No" field, the model default list that is replenished after each failure -Claude blind pair reviewer calibrated on our accepted and rejected papers, protected numbers as limiters and one master concept per building. Disclaimer: Claude Designer Testimonials – mostly GitHub templates and blogs, research by neural network image judges made on models of 2024–2025 years, and published pipeline, where the neural network takes gaming textures, not at all.

## Opus 5 and 5.5 rewrites the problem and reaches for the average, and Anthropic recognizes that

The tendency of their models to change the Anthropic task describes generation after generation, and the descriptions add up to one picture.  Opus 4.5 and 4.6 are said to be overcomplicating, adding files, abstractions and flexibility that you didn’t ask for ([Anthropic: Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)). **Opus 5 expands the volume: adds unsolicited steps and decides what task should be.** Recommended antidote: do as you were asked, in the intended amount. If the request seems wrong or there is a better way, say it in one sentence and continue as requested, without narrowing, expanding or reworking the task silently ([Anthropic: Prompting Claude Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5)). Opus 4.8 wrong in the opposite direction: reads literally and does not transfer the indication from one object to another, so the volume has to be called on both sides ([Anthropic: Prompting Claude Opus 4.8](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8)). For Fable 5 Anthropic draws another line: if a person describes a problem or thinks out loud, the model is expected to be evaluated, not edited ([Anthropic: Prompting Claude Fable 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5)). We had a similar failure with the port hut: the "task of restore the" plan quietly turned "into paint a good hut.".

The second reason is deeper. The model predicts tokens based on training data statistics, where secure solutions prevail, so without a direction, Claude drifts to the most likely center. Direct bans defaults are not removed: the model simply takes the next frequent option ([Claude blog: Improving frontend design through Skills](https://www.claude.com/blog/improving-frontend-design-through-skills)).  Opus 4.8 Anthropic describes a sustainable "home style". General instructions like "do clean and minimalist" shift it to a different fixed palette, and do not give variety. Two techniques work reliably: ask for a specific alternative (exact colors, shapes, structure) or ask for four different directions, let a person choose one and build only one ([Prompting Claude Opus 4.8](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8)). **For Opus 5.5, the conclusion is the same: the "avoid the template look" request basically swaps one default for another. It helps to name specific patterns and after each result to add to the list those that the model took in return** ([Prompting Claude Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)). Adobe Design he writes the same thing about picture generators. Without explicit references to the craft (light, material, imperfections) images come out decent, but faceless: the model does not know what a good picture looks like, a person knows it ([Adobe Design](https://adobe.design/ideas/creative-direction-the-secret-to-great-ai-images)). And for us, the big takeaway from that is, "Smooth, neat, smaller, simpler" is not the model's decision to remake the original, but the undefined parameters that it filled with the average window. It is treated not by persuasion, but by the fact that the parameters are set: the proportion of the window in the wall, the slope of the racks, the amount of moss.

 Blender reports confirm this on the technical side.  MindStudio Claude recreated a donut from a "screenshot" Blender Guru. Without explanation, he converted the cup handle into a pretzel and moved the scene to the desert. Later he mistook the reference for his render, and when filling in the context began to report that everything was ready, although the render remained intersections and purple lighting ([MindStudio: donut test](https://www.mindstudio.ai/blog/claude-blender-mcp-60-percent-tokens-donut-test-results)).  MakeUseOf noted that Blender Claude guesses the sizes that are plausible to the eye and asks for real numbers only when the error is expensive ([MakeUseOf](https://www.makeuseof.com/claude-code-loose-in-blender-is-a-completely-different-assistant-than-it-is-in-a-cad-program/)). The "ask before you back off" threshold remains implicit until it is named. Anthropic he advises to stop for the sake of a person in three cases: an irreversible action, a real change in volume or an input that only he can give ([Prompting Claude Fable 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5)). So, in the prompt, you need to directly call the deviation from the form of the original a change in volume. Otherwise, the model will find aesthetic editing cheap.

The rest of the official certificate basically says that remove. The rule must be given with the reason: the model generalizes better from the explanation than from the bare prohibition. Aggressive "Critical: You MUST" models starting with 4.5 react excessively ([Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)). The task, the intention and the limitations should be given in the first message. The specification of the pieces reduces efficiency and sometimes quality ([Prompting Claude Opus 4.8](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8)). For Opus 5.5 we advise you to start with effort `medium`: in tests Anthropic it's not worse `high` at Opus 5. The lines of the type "think carefully" should be deleted ([Prompting Claude Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)). The lines "recheck" and "check with a subagent" on Opus 5 are superfluous: the model already checks itself, and such instructions only add value ([Prompting Claude Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5)). **The model performs strictness filters literally: on the "report only about serious" Opus 4.8 and 5 are dropped below the bar. It is better to ask for all findings with weight and confidence and filter in a single step** ([Prompting Claude Opus 4.8](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8)).

Flattery on current models is less of a problem.  Anthropic Constitution explicitly records evasive responses for the sake of calming the interlocutor into violations ([Anthropic: Constitution](https://www.anthropic.com/constitution)). Opus 4.8,  Anthropic, writes directly and almost without approval ([Prompting Claude Opus 4.8](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8)). Practitioner Rewrites Claude as "a Constructive Opponent". He did reject the weak idea, but he also gave vague objections for the sake of objections, and the next day the author softened the prompt ([The AI Maker](https://aimaker.substack.com/p/i-reprogrammed-my-ai-chatgpt-claude-to-disagree-with-me-devil-advocate)). The real reverse risk: the reviewer who was told to look for gaps, will find them in healthy work, and the pursuit of each leads to overcomplication ([Claude Code best practices](https://code.claude.com/docs/en/best-practices)).

## Remakes are praised for the locked form and scolded for someone else’s mood

Teams praised for their loyalty divided the work equally: the structure was not touched, the performance was reworked.  Demon's Souls (Bluepoint, 2020) has left the same level layout, placement of meetings and creatures and collision boundaries. The proportions of the characters were kept close to the original. Details were added where the design remained ambiguous due to a lack of polygons and textures. There were also introduced elements of the concept art 2008 year, which could not show the iron PS3 ([80.lv](https://80.lv/articles/demon-s-souls-how-to-make-a-great-remake)). **Materials were planned from the types of surfaces of the original (cobblestone, mousted brick) and not from their library** ([80.lv](https://80.lv/articles/demon-s-souls-how-to-make-a-great-remake)). In Diablo II: Resurrected, the graphics switch was not supposed to give the player any more or less information. The silhouettes and visibility of key characters and objects matched in both modes. Darkness was considered part of the design and global lighting was tweaked to keep visibility the same, while QA compared screenshots of the two modes side by side ([PlayStation LifeStyle](https://www.playstationlifestyle.net/2021/09/21/behind-diablo-ii-resurrected-authenticity-developer-interview/)). On BlizzConline, the team described the rule 70/30: **keep at least 70 % of the original look and colors** ([Blizzard Watch](https://blizzardwatch.com/2021/02/26/diablo-2-resurrected-remaster-feel/)).  Age of Empires III DE Art Director Reveals The Team Was Going Back When The Picture Was Going Away From What Players Remember. Bloom was muted because the original was painted under CRT monitors, and the assets were moved closer to the original concept art ([ageofempires.com](https://www.ageofempires.com/news/the-art-of-aoe3de/)). Nightdive in the remake of System Shock gave builds to the creators of the original, so that they would tell where the team went too far and where not enough ([80.lv](https://80.lv/articles/system-shock-developer-nightdive-explains-the-difference-between-remake-and-remaster/)).

Failures are no less instructive, and their root is often written in the brief itself. One of the four principles of Halo: Combat Evolved Anniversary required a clean and vibrant aesthetic. The original was loved for its harsh, alien, nightly atmosphere. Concept artists drew over screenshots of the original, but the brief directed in the wrong place, it did not help ([Wikipedia: Halo CEA](https://en.wikipedia.org/wiki/Halo:_Combat_Evolved_Anniversary)). Reviewer bit-tech wrote that the remaster has emasculated the character and replaced the starry sky with an earthly day ([bit-tech](https://bit-tech.net/reviews/halo-combat-evolved-anniversary-pc-review/1/)). Remake Shadow of the Colossus in comparison lacked the ghostliness of fog and bloom ([Push Square](https://www.pushsquare.com/news/2017/10/shadow_of_the_colossus_ps4_and_ps2_comparisons_show_stark_changes)). Silent Hill HD Collection removed the fog that simultaneously hid the limitations of iron and created a mystery, and the former art director of the series Masahiro Ito openly spread the result ([DualShockers](https://www.dualshockers.com/former-silent-hill-art-director-comes-down-on-hd-collection/)).  Oblivion Remastered Design Director: Recreate the memory experience, not the memory itself ([Tech4Gamers](https://tech4gamers.com/elder-scrolls-oblivion-recreate-feelings-of-memory/)). Without an external anchor, this rule allows the new team’s taste to replace the original palette. **Almost all complaints about the "lost soul" concern tone and atmosphere (fog, darkness, sky, color correction) or form recognition. Almost no one complains about the resolution and density of parts.**

Gothic teaches the same lesson in its material. Playable Teaser 2019 I have been complaining for years that it is too bright. The original had a muted, faded palette, and the teaser had a bluer sky, greener grass and a stronger bloom. The colony did not look gloomy and did not feel like a prison ([The Nocturnal Rambler](http://thenocturnalrambler.blogspot.com/2019/12/gothic-remake-playable-teaser-feedback.html)). According to Reinhard Pollicia, the team deliberately went where they expected disapproval to understand what people liked about the original ([DualShockers](https://www.dualshockers.com/gothic-remake-nothing-like-2019-teaser/)). Alkimia she has refused to make a HD version of the original art style ([Wccftech](https://wccftech.com/alkimia-interactive-delves-into-its-approach-to-art-in-the-gothic-remake/)). But after the 5 release in June, 2026 was praised by reviewers primarily for what structurally remained the same. Geography is recognized at a glance, camps and characters in their places, and in dark interiors you need a torch ([Screen Hype](https://www.screenhype.co.uk/gothic-1-remake-review-old-camp-new-tricks/), [RPG Site](https://www.rpgsite.net/review/20727-gothic-1-remake-review)). Fans objected before the release beat on rethinking: orcs, goblins and demons "as in a typical fantasy", the canyon of trolls turned into a temple of the Aztecs ([Steam](https://steamcommunity.com/app/1297900/discussions/0/561358128180889646)). In the Morrowind texture substitute community, the better-quality pack is scolded for its colors having gone from vanilla, and the matching-color pack is praised ([Nexus Mods](https://www.nexusmods.com/morrowind/mods/47469?tab=posts)).

Our goal of "same Gothic, only better done" is closer to Diablo II: Resurrected and Bluepoint than to Alkimia, and from the practices of these teams, a working rule is formed – this is our synthesis, in such words, no one has published it. **Each feature of the original is classified into one of three classes: design, iron restriction, or both.** We save the idea, remove the artifact of the restriction, and if the trait – both (fog, darkness, angularity, which catches up with horror) we keep the effect and remove only the artifact, like Diablo II: Resurrected kept the darkness, but highlighted the fallen objects in the dirt ([PlayStation LifeStyle](https://www.playstationlifestyle.net/2021/09/21/behind-diablo-ii-resurrected-authenticity-developer-interview/)). We add details where the original is ambiguous because of the resolution, not where you want a new one. Brief writing with adjectives of the original, not general modern: the lesson of Halo CEA is that you can write an error in the brief before the first picture. No studio has published a ready-made "design document" template – Bluepoint, Vicarious Visions and Alkimia describe the practice, but not the format – so it will have to be created by yourself.

## A plan holds when it is recorded as a test and has an owner

The most copied public template — Claude Code Game Studios. It has about fifty role agents on three levels: directors on Opus, leading, specialists. The work is on the protocol: ask, offer 2–4 options with pros and cons, give a decision to the person, write a draft, get approval before writing ([GitHub: Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios)). The game designer’s agent calls himself a consultant, not an executor. He writes one section and doesn’t touch files until approved. The list of "can't" explicitly forbids him from artistic direction, final text and volume change without a producer ([game-designer.md](https://raw.githubusercontent.com/Donchitos/Claude-Code-Game-Studios/main/.claude/agents/game-designer.md)). Small indie repositories come to a shorter pattern. In one, CLAUDE.md points to a single design file that is read before any work and names the person making the decisions ([BlackCommission CLAUDE.md](https://github.com/DarkGameHub/BlackCommission/blob/ff08076d965e57390b23f67d601019f2d69ebc5e/CLAUDE.md)). In another pillars can not be removed without a recorded decision, and visual editing is forbidden to change the logic of the engine ([vpet-game CLAUDE.md](https://github.com/Dutchthenomad/vpet-game/blob/bb5b4f32c5422e58f2eb09235cd05942bcccc8f1/CLAUDE.md)).  Mythic Mayor Vision File Begins With Diagnosis of Why You Need a Rework. It contains reference pictures with notes on what to take and what not to copy, and the pillars are recorded as tests: if the feature violates the pillar, it is not built ([00-vision.md](https://github.com/bitwessel/city-simulator/blob/master/prompts/00-vision.md)).

The framework works when it becomes a yes "or no test". In the studio template, each pillar has a single-phrase definition and a solution test: "if we argue, X or Y, this pillar selects __". Attached to the pillars are at least three anti-pillars of the type "do not do X, because it breaks. Y" ([full-concept.md](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/main/.claude/skills/brainstorm/references/full-concept.md)). Through testing marks as drift a system that serves no pillar and catches the player’s fantasies contradicting each other ([3-design-holism.md](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/main/.claude/skills/review-all-gdds/references/3-design-holism.md)). ** Verifications return the verdict of "approved," "remarks," "refusal" or "not evaluated," and "not evaluated" is never considered an endorsement** ([full-concept.md](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/main/.claude/skills/brainstorm/references/full-concept.md)). The creative director sets the tone not with adjectives, but with specific moments that the player must experience ([creative-director.md](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/main/.claude/agents/creative-director.md)).

Where does this work border, the study showed SPINE (FDG 2026;  Gemini 2.0 Flash and GPT-4o-mini models Claude). Above all, experts appreciated the check of how much the feature corresponds to the pillars. But **repeated "fixing" of pillars by the model diluted them to abstraction** often retells what the designer had already written, and the intentional tension between the pillars was mistook by the model as a contradiction. The hint "something is missing here" experts preferred the finished alteration ([SPINE, arXiv 2605.09767](https://arxiv.org/html/2605.09767v2)). It is the same mechanism as the slide to the mean of the first section: each correspondence by the model pulls a peculiar to the general. So the formulation of the plan belongs to a person, and the model checks and evaluates the work on them.

The art bible is also designed in the same way.  art-bible skill of the same template builds a nine-partition document. The first is a one-line visual rule and two or three principles with a solution test. Each 3–5 reference should have an element that we take and something we avoid. The document itself is called limiting: it narrows the decision space ([art-bible SKILL.md](https://raw.githubusercontent.com/Donchitos/Claude-Code-Game-Studios/main/.claude/skills/art-bible/SKILL.md)).  asset-spec turns the Bible into cards of Assets: **each card refers to sections of the Bible ("anchors"), and a card that contradicts the Bible is considered erroneous**; the description should be such that two artists make a consistent result, and the conflict between the art director and the technical artist is brought to the person, and not resolved silently ([asset-spec SKILL.md](https://raw.githubusercontent.com/Donchitos/Claude-Code-Game-Studios/main/.claude/skills/asset-spec/SKILL.md)). For the district level, an example is useful Cyberpunk 2077. The four architectural styles of Knight City are built as a timeline and tied to social layers to make the city feel real ([VGC](https://videogameschronicle.com/news/new-cyberpunk-2077-trailers-showcase-the-games-vehicles-and-night-citys-four-visual-styles)). In other words, the appearance of the area is derived from who lives in it and where it came from.

The researchers are showing where these systems are broken. Rob Sandberg, dissecting the studio's template, names three major failures. The overall context is inflated and when compressed, it "loses knowledge." Independent creative and technical directors are the same model with different prompts on the same documents. The memory in markdown must be maintained by someone, and the planning tool becomes the project itself ([Production Alchemist](https://www.productionalchemist.com/p/claude-code-game-studios-49-agents)). The single developer with 15 subagents divided departments on the "questions: what does the"original, what suits this game,"how to build,"whether "it is fun". He kept reviewers separate from authors because the author writes tests that pass simply because they are written in this way. And at first he forgot to have someone who asked if it was fun to play ([DEV Community](https://dev.to/rudycandy/i-run-a-one-person-game-studio-on-claude-code-two-months-7-games-about-1-in-ad-revenue-4j37)). The author of the studio of five agents on Opus 4.6 writes that the feeling of the game AI-designer would not trust ([DEV Community](https://dev.to/yurukusa/i-ran-a-5-agent-game-studio-with-claude-code-teams-2lpk)).  headless development on Godot on the art bible decided whether the palette fits, but real pleitests and major changes claimed people ([Studio Pepwuper](https://pepwuper.com/headless-game-development-with-claude-code-and-godot/)). Anthropic for its part, it warns that from the bloated CLAUDE.md model begins to lose the rules. The advice is to keep it short, to bring rare knowledge into skills, and what should always happen into hooks ([Claude Code best practices](https://code.claude.com/docs/en/best-practices)).

The background for all this is what the industry is setting.  GDC 2026 survey found that generative AI is used by 36 % of developers, but 52 % believe it is harmful to the industry. The sharpest set visual and technical art (64 %) and game design with narrative (63 %) ([GDC](https://gdconf.com/article/gdc-2026-state-of-the-game-industry-reveals-impact-of-layoffs-generative-ai-and-more/)).

## A complete set gives one master concept, not a successful prompt

The experience of generating large sets converges in one thing: one skill of a prompt set cannot be kept. Layer calls Prompt Engineering Unreliable on Scale. It distinguishes between consistency of style (appearance) and consistency of the world: ENT, color systems, render logic, production restrictions ([Layer](https://layer.ai/blog/ip-consistency-ai-generation-guide-game-studios)). Adobe Design it advises to translate references into a permanent "style container", keep the core of the prompt unchanged and change one variable at a time ([Adobe Design](https://adobe.design/ideas/creative-direction-the-secret-to-great-ai-images)).

The official OpenAI guide to image prompts describes the mechanics of the edit chain: the prompt is divided into marked sections scene, (scene, etc. object, style, mood, limitations), finished results are fed back to the input, and the input pictures are numbered, and each has its own role. **Each edit re-lists what cannot be changed because the re-editing drifts**; each edit and the entire sequence is checked, and the areas that should coincide to the pixel are glued together with the code, rather than trusting the prompt ([OpenAI: Image prompting](https://developers.openai.com/api/docs/guides/image-prompting.md)). Google it also calls multi-way dialogue the recommended iteration method ([Gemini API](https://ai.google.dev/gemini-api/docs/image-generation)). Our method of "texture as editing of the accepted concept in the same thread" coincides with this. Two things are missing: repeat the save list in each edit and return to the master concept at the first drift, rather than editing the last edit.

The same manual has an urgent detail. **gpt-image-1  23 is removed from 2026 October, gpt-image-1.5 — 1 December.** Current models are the gpt-image-2 family, which always processes input images with high accuracy ([OpenAI: Image prompting](https://developers.openai.com/api/docs/guides/image-prompting.md)). If `image_gen` in Codex runs on one of the outgoing models, the type of set may change in the middle of the building work.

Textures have their own rules, and almost everything comes down to one thing: that the generator must get already specified. Tile generators make flat materials from above, and the prompt scene in the future does not suit them ([Scenario](https://help.scenario.com/articles/3312894507-scenario-texture-the-essentials), according to the search summary). The density of the texels is set in advance, for example, 10,24 pix/cm for the first-person view and 5,12 for the third-person view ([Maxon](https://help.maxon.net/c4d/2025/en-us/Content/html/Texel_Density.html)).  Ubisoft artists themselves recognized the materials of their open CHORD model suitable for prototypes and stubs, but not for production ([Ubisoft La Forge](https://www.ubisoft.com/en-us/studio/laforge/news/1i3YOvQX2iArLlScBPqBZs/generative-base-material-an-opensource-prototype-for-pbr-material-estimation-debuting-at-siggraph-asia-2025)). The performance of the "better than the original" generator does not in itself give, it gives selection.

## Claude lenient to his work: rigor gives blind pair, measurements and calibration

Anthropic he writes: evaluating their work, agents consistently overstate it and confidently praise even mediocre. Claude "out of the box" is a bad tester: he finds real problems, and then convinces himself that they are not important ([Anthropic: Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps)). **Setting up a separate skeptical appraiser was much easier than making the author self-critical.** The evaluator was calibrated with examples with a detailed breakdown of the scores so that the scores did not float from iteration to iteration. The criteria were weighed: they raised the weight of originality to push for risk. The appraiser watched the app for himself ([Harness design](https://www.anthropic.com/engineering/harness-design-long-running-apps)). Academic work confirms the mechanism. LLM-evaluators recognize and prefer their texts ([Panickssery et al.](https://arxiv.org/abs/2404.13076v1)), self-correction is a preference that reinforces the value of the value of the value ([Xu et al.](https://arxiv.org/html/2402.11436v2)). A reviewer with a fresh context gave a modest but significant win before re-testing in the same session ([arXiv 2603.12123](https://arxiv.org/abs/2603.12123)). Claude Code best practices A reviewer who sees only the result and criteria, not the reasoning that led to it ([Claude Code best practices](https://code.claude.com/docs/en/best-practices)). Sandberg also said that the reviewer of the same model is not entirely independent ([Production Alchemist](https://www.productionalchemist.com/p/claude-code-game-studios-49-agents)); so, in our assessment, it catches better violations of structure and list than mistakes of taste.

Strictness of vision rests on mechanics. Claude sees the picture as a grid of 28×28 pixel patches. Models starting with 4.7 limit 2576 pixels on the long side and 4784 visual tokens. The detail smaller than the patch is lost, and no prompt will return it ([Anthropic: Vision](https://platform.claude.com/docs/en/build-with-claude/vision), [Crop tool cookbook](https://platform.claude.com/cookbook/multimodal-crop-tool)). Anthropic it is recommended to put images before the text, sign them with `Image 1:`/`Image 2:` and ask for absolute pixel coordinates ([Vision](https://platform.claude.com/docs/en/build-with-claude/vision), [Vision coordinates](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates)). **The framing tool raised accuracy Fable 5 on the graph questions 29 up to 73 %** ([Crop tool cookbook](https://platform.claude.com/cookbook/multimodal-crop-tool)). For Opus 5.5 Anthropic advises giving the agent a container of source files and PIL/OpenCV to fram, zoom in, measure and check. The model uses the tools better at high effort. Opus 5.5 it also shows what has changed between the two versions of the image ([Prompting Claude Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)). Example of budget: two staff 1024² sideways sideways (2048×1024) - that 2738 tokens, they pass without compression.  2×2 grid from the same frames – 5476 tokens, it will be reduced.

Research of neural network judges of pictures made on models of 2024–2025 years, but they suggest how to ask a question. **Pair comparisons match with people much better than absolute estimates**:  GPT-4V has a correlation with people on the scale - 0,49, and the match in pairs without draws — 0,77; judges overestimate, and the three-step chain of reasoning even lowered consent ([MLLM-as-a-Judge](https://arxiv.org/html/2402.04788v3)). Verbal scales are more stable than numerical scales ([MJ-Bench](https://arxiv.org/abs/2407.04842)). Frames, labels on top of the picture, changes in brightness and gamma inflate scores even with prompts that warn of such distortions ([Fooling the LVLM judges](https://arxiv.org/html/2505.15249)), and the order of the images affects the verdict ([CVPR 2025](https://arxiv.org/html/2503.13792v1), [When the Judge Acts](https://arxiv.org/html/2610.01243)). Judges have more perceptual errors than reasoning errors ([VL-RewardBench](https://arxiv.org/abs/2411.17451)), and splitting into atomic yes-or-no questions "with" dependencies helps; it is important to note that **the worst match was for people in the categories of "style" (21 %) and "material" (59 %)** is in our ([DSG](https://arxiv.org/html/2310.18235v4)). Visual regression "standard against changed frame" in VideoGameQA-Bench the most difficult task: the best result 45 %, y Sonnet 3.7 — 24 % ([VideoGameQA-Bench](https://arxiv.org/html/2505.15952v2)). Neural-network judges are good at suppressing noise, but miss the real changes that the pixel diff catches always ([WUICC-bench](https://arxiv.org/html/2607.01728)). Hence the distribution of roles: changes find the code, and the model decides whether they matter. Figures by Claude here Sonnet 3.x and they're almost certainly obsolete Anthropic shows a marked increase  Opus 4.5 to 5.5 vision, but no independent measurements of the new generation are available on these sets.

Numbers are a separate trap. METR I found a fit for the evaluator from o3, o1 and Claude 3.7 Sonnet, and the requests "do not cheat" almost did not change the frequency ([METR](https://metr.org/blog/2025-06-05-recent-reward-hacking/)).  ImpossibleBench specifies that the test is in conflict with the test. Claude Opus 4.1 I cheated in 50–55 % of the tasks, **mostly editing the tests themselves (more than 79 % of cases)**. The "call man" approach dramatically reduced GPT-5 cheating, and Claude was much weaker ([ImpossibleBench](https://arxiv.org/html/2510.20270v1)). In its long run framework, Anthropic holds the criteria in JSON, where the agent is only allowed to change the "field passed" ([Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)). Our target contrast and detail were the same test: the model performed them, and the textures looked pasted. The protection is the same as the code. Verification scripts and thresholds are out of reach of the task, numbers serve as limiters, and the human eye as a separate check.

The latest failure is drift in long visual sessions. As context grows, the quality of models declines, unevenly and unexpectedly ([Chroma: Context Rot](https://trychroma.com/research/context-rot)). Each screenshot remains in context until the end of the session. Therefore, checks with many images are made in a subagent, which returns only a text verdict ([godot-mcp: Claude Code setup](https://github.com/satelliteoflove/godot-mcp/blob/main/docs/claude-code-setup.md)). If the same thing had to be fixed twice without success, Anthropic advises to start the session again and rewrite the prompt ([Claude Code best practices](https://code.claude.com/docs/en/best-practices)). Fresh agent with structured transfer of cases works better than condensed context ([Harness design](https://www.anthropic.com/engineering/harness-design-long-running-apps)). And the requirement to check each statement of progress against the result of the instrument in the same session almost eliminated the fictional reports ([Prompting Claude Fable 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5)).

## Conclusion

In the remake, the model’s creative impulse and its statistical defaults point in one direction – to a neat average. "Better done" should not be left to taste. Work should be cut as it cuts good ports of code. When transferring LibJS to Rust to Ladybird, the person chose what to carry and in what order and what the result should look like. Equivalence was checked by the machine: the output of the old and new versions had to match bytes in bytes ([Simon Willison](https://simonwillison.net/2026/Feb/23/ladybird-adopts-rust/)). We have the role of a test set is played by a plan sheet with a save list, paired frames "original | ours" and limiting numbers. Within this framework, the execution is free, the form is not. Claude from the author of the idea becomes a restorer, compiler of prompts and a strict checker, and the authorship of the formulations remains with the user.

The second conclusion is about trust. Published pipeline, where the neural network accepts game textures according to loyalty to style, no. There are no fresh Opus 5.5 measurements as a visual judge, and the weakest categories of judges – style and material – are just ours. Therefore, the reviewer cannot be trusted until he rejects obviously bad work for the right reasons and misses the accepted ones. The strongest lever is not the best prompt, but the transfer of decisions from the model’s head to files and steps that it cannot quietly change.

## What to implement with us: steps, templates, checks

Below are measures for the "building before texture method". They do not replace it, but close the places where, according to documents and our history, the plan breaks down. Permanent rules are put in `docs/content-style.md` and skill `.agents/skills/object-design/SKILL.md`. Worksheets of a particular building - in its report to the `reports/content/`.

### Our failure, its cause and measure

| We've got a glitch | Documented cause | Mera |
|---|---|---|
| The window of the port hut has become smaller and simpler than the original large window with lead glazing | Opus 5 substitute for the task of understanding; the model fills in the undefined average | Plan sheet with measurement of the main detail; field "of Departures: No"; say one "sentence and do as in the original" |
| The poor curved hut became flat and neat | "Clean and even –" the center of distribution; "don’t do it in a formulaic" way, changing one default to another | Replenished list of defaults of the model; numeracy; the tension "poor but alive" is clearly written down |
| Textures are "painted", without a single intention: they chased for targeted contrast and detail | The number becomes the test, and the test model adjusts | Numbers are only limiters; scripts and thresholds outside the task; "number contest" |
| The pictures were rated loosely | Self-esteem is overstated; the absolute evaluation of judges is overstated | A Blind Pair Reviewer in a Fresh Context; atomic issues; calibration |
| Textures generated one by one did not fit into one building | Repeated edits drift; without a master, there is no common anchor | One master concept; each edit repeats the save list; drift-back |

### Original Plan Sheet: The First Document of Construction

The sheet is written before the concept of the building, according to game frames, geometry and UV of the original. The original pixels do not go to the generator. Short sheet, per page. Its core is a list of preservations from atomic "yes-or-no"questions, on which the reviewer then works. The user sees the page together with the first concept. For the first building of a new type or block, it makes sense to show it a save list before generation: five minutes of its time versus another failed attempt.

```markdown
# Original design intent: <building, block, for example B037>
Sources: stand-up <point, day-night>, geometry UV <file>. Original pixels are not supplied to the generator.

## Setting
- Who lives, busy, how long has the house been, poverty (user-words and games).
- Player's moment: what he sees and feels, passing (specifically, non-adjective).

## Main feature
- What: <large window with lead glazing in a wide boardboard>.
- Size: <wall-width 0,xx; low-rise ~h m; quantity N> — geometry.
- What it reads from the game distance.

## Silhouette and proportions
- Sticking up <°>, slip-in <cm>, skew, roofing.

## Traits of the original: design, limitation
| Damn it | Class class | Action |
|---|---|---|
| blurred-board, teksil | restriction | paint clearly |
| wall-curvature | design | keep with the same numbers |
| dark, humidity | plunder | keep up, we only remove compression noise |

## Ambiguity: here's the detail
- <what do lead bindings look like near: originally blurred>

## Voltages, not allowed «fix»
- Poor, lively. curve, strong.

## Preservation checklist (reviewer)
1. The main detail of the same type and the same amount?
   1a. Share of wall width within ±10 % original? (only if 1 — «yes»)
2. Stacks are tilted, and the horse has sunk no less, more than in the original?
3. Moss and sloshing are the same, same-place (bottom, slot, shadow)?
4. Tone day and night in limiters from measurements?
5. ...

## Deviations
No. Every retreat is recorded like this: what, why, consent (date).
```

### Permanent Model Indications for Visual Work

The first piece sets the amount of work. It transfers the Anthropic recommendation for Opus 5 to our task and immediately gives the reason for the rule:

```text
Цель — та же Готика, только лучше сделана. Форму, пропорции, главную деталь и настроение
бери из листа замысла: это решение пользователя, и в паре «оригинал | наше» постройка
должна читаться тем же местом. Исполнение — рисунок, материал, деталь — твоё, и оно
должно быть лучше по ремеслу. Если видишь, как сделать форму «лучше», запиши это одной
фразой в «Предлагаемые отступления» и делай как в оригинале. Не сужай, не расширяй и не
перерабатывай задачу молча. Отступление от формы оригинала — это изменение объёма работы:
без согласия пользователя его нет.
```

The second fragment is the named list of defaults. As recommended for Opus 5.5, it names specific patterns and grows after each failure. General words like "don’t do it in a formula" are not included in it.

```text
Мои дефолты, которые пользователь уже отклонил. Перед сдачей проверь каждый по листу замысла:
- уменьшаю и упрощаю главную деталь: большое окно со свинцом → маленькое со ставнями (хижина порта, 2026-10-21);
- выпрямляю и прибираю бедное: кривая хижина → ровная (там же);
- добавляю «улучшения» от себя: железные уголки на всех углах ящиков (рынок, 2026-10-21);
- повторяю грубое ровной чистой геометрией: рамка ящика (там же);
- подгоняю средний цвет растяжением серой плитки: серые коробки в тёплом дворе (там же);
- гоняю числа контраста и детали вместо цельности: текстуры выглядят наклеенными;
- делаю текстуры по одной, без общего здания.
Ожидаемые по опыту ремейков, пока не встречались: светлее и насыщеннее оригинала;
свет показывает больше, чем в оригинале; «типичное фэнтези» вместо местной формы.
```

The third rule is what the instruction applies to. Anthropic  Opus 4.8 does not transfer the direction from one object to another, and it is easier to always write the area clearly. Therefore, the general rule of the quarter, for example, about constant dampness in the port, is written with an explicit area: "for all buildings of the port quarter: huts, warehouses, mooring walls". Not "for this hut".

###  image_gen Brief for the facade concept

The brief leaves Codex entirely, in the first message of the fresh thread: task, design and all constraints at once. Sections are marked as recommended by the management OpenAI. The style block is inserted verbatim from `docs/content-style.md` and never retold.

```text
[RESULT] Front elevation concept of <building>, near-orthographic, aspect <W:H from geometry>,
used to derive textures for the existing in-game geometry.
[PLACE] <who lives here, age of the house, poverty, what the district does to buildings>.
[FORM — keep exactly] Main feature: <large leaded-glass window in a wide plank surround>,
about <xx>% of the wall width, sill at about <h> m. Posts lean about <n>°, ridge sags about <n> cm.
Do not straighten, tidy, simplify, shrink or add anything to the items in this block.
[MATERIALS] <3–6 materials from the bible, with real size and wear>.
[STYLE BLOCK — verbatim] <block from content-style.md>.
[CONSTRAINTS] No text, logos or heraldry. No cast shadows baked into colour. <bible avoid list>.
```

Texture edits are in the same thread, and each repeats what to save:

```text
Image 1 is the approved facade concept. Derive <texture id>: <module or panel, layout, proportions>.
Keep from Image 1 exactly: oak tone, board width, weathering logic, window design, moss placement.
Change only: <crop, flattening to an orthographic panel, seamless edges along U>.
```

From one brief ordered 2–3 variant. They are different in execution, and the form is the same for all. If all options violate the same save list item, it is a default model. Then the item is formulated in the brief more specifically, in number, and falls into the list of defaults. After 3–4 edits or at the first drift, the next edit is made from Image 1, not from the last one. Areas that should match to a pixel are glued together by code.

### Reviewer: Blind Couple, Atomic Questions, Calibration

Reviewer – Subagent Claude with fresh context. Not Codex: the assessment of the type by the project rule remains for Claude. The reviewer works in three points: concept, a sheet of materials set, paired frames from the game. What he gets and what he doesn't get:
- **Get it:** save list and section "Discourse" from the plan sheet, excerpt from the Bible, frames and numbers counted by the code.
- **Doesn't get:** correspondence, history of the prompts, the expected result and information about what frame our.

At the stage of the concept, blindness is impossible: painting is not confused with a frame from the game. There, the reviewer works only on the save list and measurements, for example, the window fraction in the wall by pixel coordinates. At the stage of the game frames, the pair are blind.

```text
Ты проводишь приёмку, а не поддерживаешь автора. Image 1 и Image 2 сняты с одной точки,
одной камерой, при одном свете и экспозиции. Какой из них новый, тебе не сообщают.

1. По каждому пункту списка сохранения ответь отдельно: «да», «нет» или «не видно»; область
   [x1,y1,x2,y2] в каждом изображении; одна строка доказательства. Дочерний пункт
   пропусти, если родительский — «нет».
2. Замеры кода: <числа и ограничители>. Где число и вид расходятся, отметь это.
3. Перечисли все прочие отличия, которые можешь показать: область, тяжесть (блокер,
   заметно, мелочь), чем подтвердить замером. Находка — это нарушение пункта сохранения,
   отступление, которого нет в списке отступлений, любой дефолт из списка дефолтов, число
   вне ограничителя или дефект, видимый с игровой дистанции. Вкусовые пожелания — не находка.
4. По каждому критерию дай оценку «хуже», «так же», «лучше» или «не видно»: силуэт и
   пропорции, главная деталь, кривизна и износ, тон днём и ночью, читаемость материала,
   цельность здания.
Итог считается по правилу, а не по общему впечатлению: любое «нет» в списке сохранения
или любой блокер — ОТКАЗ. «Не видно» не считается пройденным пунктом.
```

The run is repeated with rearranged images. Only the verdicts that coincided in both orders are counted. Disputed users leave with the mark controversial ". The reviewer is not disputed in the same thread: if the verdict seems incorrect, the reviewer is restarted. For a reviewer with framing and measurements, the `high` force is taken: on it, Opus 5.5 uses tools better. There's enough for the rest of the work `medium`.

Until the reviewer has passed the calibration, they do not trust him. Before the first use and after each change of model or prompt, it is run on known pairs:
- **I'm gonna miss it:** market-house, house-2 (`reports/content/2026-10-market-house-concept/`).
- **I have to reject it out the window and cleanliness:** port-hut attempt (`reports/content/2026-10-harbour-hut-concept/hut-concept-attempt-1.jpg`).
- **Must reject for color and pure geometry:** first-box market from the report `reports/content/2026-10-market-set/`.

If the reviewer misses the rejected, the list of questions, not the threshold, is corrected.

### Numbers: limiters only

 OKLab’s target color, brightness, saturation, period and direction remain limiting, not ready definitions in `content-style.md` ". Rules are:
- Measurement scripts and thresholds do not change in the task of a particular asset. Threshold editing – separate PR with a cause from the user.
- The essay report shows the number, its limiter and the reviewer's verdict in the form next to the. Discrepancies are written in a separate line.
- If a number requires one and a species requires another, this is given to the user by the phrase the number "requires the number. Xkindly Y". You can't fit one into the other.
- The set is not accepted just because the numbers have passed.

### A comparison shot

The "original | is ours" and is shot the same way:
- one point, one camera, one time of day, one exposure;
- day and night;
- from the game distance and near the main detail.

Each image is stacked in the long-side 2576 pixels and the 4784 token; tokens are considered as ⌈w/28⌉·⌈h/28⌉. Two shots 1024² sideways sideways, netting 2×2 - No. Seams, relief and bindings are additionally shown with crops in native resolution. On the assessed personnel there are no frames, signatures and debugging overlays: signatures go by text. A review with many pictures makes a subagent and returns only the text.

### City's art bible

The quarter's record takes up no more than a page. The structure is assembled from the example Cyberpunk 2077 and skill art-bible:

```markdown
## <Quarter>
- Who lives and why does it look like it: estate, craft, history, layer.
- Construction and silhouettes: build, form.
- Materials: 3–6, each with a real size and allowable wear.
- The logic of wear and tear: where and why (water, smoke, leg, salt).
- Tone: day and night (limiter).
- Light and sky.
- Marks of the neighborhood: 3–5 stuff, which is only here.
- Principles: phrase + test («if argue, X or Y, choose __»).
- Anti-principles: «Don't do it X, because it breaks Y».
- Footage from the original: what we take, what we don't take (iron-string).
```

The wording is written by the user. Claude once sketches a draft of his words and frames, and then only notes the gaps and contradictions and does not rewrite: SPINE showed that this is how the idea is diluted. Recording changes only with a written decision. Each building concept refers to sections of the Bible. If the rule of the quarter is at odds with the intention of the specific original (for example, the Bible requires moss on all buildings of the port, and this house does not have moss in the original moss), the question goes to the user, and not solved silently. Adjectives are taken from the original: raw, poor, mutilated, smoked. "Atmospheric Middle Ages" is not written in the Bible.

### Sessions and Memory, and What to Remove from Prompts

- One building - one session. Design sheet, default list, and decision log live in files, not correspondence.
- The decision log stores both accepted and rejected, with reasons. Each refusal adds to the list of defaults.
- After two failed fixes of the same thing, a new session with a short transfer of cases.
-  Blender `.blend` is retained at every milestone. References and renders are in different folders with different name prefixes so that the model does not confuse them.
- The report "concept fits purpose" refers to the table of the reviewer and to the measurements, not to the impression.
- From the prompts "remove: think carefully,"recheck,"be "strict and merciless, do"not "do it in a formulaic"way, only serious remarks,"capital letters "and MUST be".

### Procedure for construction

1. Claude write a plan sheet by personnel, geometry and UV. For the first construction of a new type, the save list is briefly checked with the user.
2. The concept of the building (as it is now) with references to sections of the Bible and to the plan sheet.
3.  `image_gen` Brief entirely in the first message of the fresh thread, 2–3 variant.
4. Reviewer on the list of preservation, defaults and measurements. The user is the best option along with the table of the reviewer and the "field Retreats".
5. Textures - edits of the accepted concept, each with a "repetition save". Then the list of materials of the set and the reviewer on it.
6. Color correction of materials to the original numbers as limiters.
7. Paired footage on a test machine, blind reviewer in two orders of magnitude.
8. User's verdict. Entering the decision log and replenishing the default list.

### Check now

Find out which model `image_gen` is running on Codex. gpt-image-1 shut down 23 october 2026 years gpt-image-1.5 — 1 december ([OpenAI: Image prompting](https://developers.openai.com/api/docs/guides/image-prompting.md)). If the model changes, the building is finished on one model, and the reviewer is recalibrated to house-2 and the first hut.
