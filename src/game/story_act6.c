/* Act VI - Post-game: Colony 6 celebration, reunions, and the road ahead. */
#include "story_scenes.h"
#include "party.h"

const Cmd sc_colony6_celebration[] = {
    S_MUSIC(MUS_COLONY6),
    S_FADEOUTW(16), S_WAIT(16),
    S_STILL(&still_colony6),
    S_FADEINW(16), S_WAIT(30),
    S_SAY(CH_TESS, 0, "Look at it. Colony 6. Standing again."),
    S_SAY(CH_PIP, 1, "The generator's stable. Water's flowing. Defenses are online."),
    S_SAY(CH_REYN, 1, "Not bad for a colony that was rubble six months ago!"),
    S_SAY(CH_TESS, 1, "Not bad for a team that wouldn't stop helping."),
    S_SAY(CH_SHULK, 0, "You rebuilt this. We just carried the materials."),
    S_SAY(CH_TESS, 2, "And the hope. Don't forget the hope. That's the part that matters."),
    S_SAY(CH_MELIA, 0, "The High Entia have sent engineers. Alcamoth's gift to the surface."),
    S_SAY(CH_FIORA, 1, "And Colony 9's sending traders! A market, Tess. A real market!"),
    S_SAY(CH_TESS, 1, "A market. In Colony 6. I never thought I'd see the day."),
    S_SAY(CH_PIP, 3, "I'm opening a workshop. Right here. Ether tech, repairs, upgrades."),
    S_SAY(CH_DUNBAN, 1, "Then this colony has everything it needs. And so do we."),
    S_SAY(CH_SHULK, 0, "The Bionis is still standing. The Mechonis too. And now... so are we."),
    S_SFX(SFX_AFFINITY),
    S_CAPTION("COLONY 6 RESTORED", 120),
    S_STILLOFF(), S_FADEINW(24),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_reunion_colony9[] = {
    S_MUSIC(MUS_COLONY9),
    S_STILL(&still_colony6),
    S_FADEINW(16),
    S_SAY(CH_DICKSON, 0, "Shulk. You came back."),
    S_SAY(CH_SHULK, 0, "We came back. All of us."),
    S_SAY(CH_REYN, 1, "Colony 9! Better than before! Look at that market!"),
    S_SAY(CH_FIORA, 1, "Dad's workshop is rebuilt. And the outlook park... it's just like before."),
    S_SAY(CH_DUNBAN, 0, "Some things are worth rebuilding. Others... we build better."),
    S_SAY(CH_DICKSON, 2, "You've earned your rest, Shulk. But the world still needs watching."),
    S_SAY(CH_SHULK, 2, "I know. The Monado and I... we'll keep watching. Together."),
    S_SAY(CH_DICKSON, 1, "Then I suppose we're in good hands."),
    S_CAPTION("THE JOURNEY CONTINUES", 120),
    S_STILLOFF(),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_night_sky[] = {
    S_MUSIC(MUS_NIGHT),
    S_STILL(&still_night),
    S_FADEINW(24),
    S_SAY(CH_PIP, 0, "The stars are different from down here. Brighter."),
    S_SAY(CH_MELIA, 0, "From Alcamoth, the sky is closer. But from the Bionis... the view is more honest."),
    S_SAY(CH_FIORA, 0, "My father used to say the stars were the Bionis' memories, scattered across the sky."),
    S_SAY(CH_SHULK, 2, "Then the Bionis remembers everything. Every battle. Every life."),
    S_SAY(CH_REYN, 1, "Even the bad parts?"),
    S_SAY(CH_SHULK, 0, "Especially the bad parts. That's what makes the good ones matter."),
    S_SAY(CH_DUNBAN, 0, "Hmph. Wise words for a night watch."),
    S_SAY(CH_TESS, 1, "Anyone want coffee? I brought enough for everyone."),
    S_SAY(CH_REYN, 1, "TESS! You're the best person alive!"),
    S_SAY(CH_PIP, 1, "She really is."),
    S_SFX(SFX_AFFINITY),
    S_STILLOFF(),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_final_message[] = {
    S_MUSIC(MUS_ENDING),
    S_FADEOUTW(24),
    S_CAPTION("SOME TIME LATER...", 120),
    S_STILL(&still_sunrise),
    S_FADEINW(24),
    S_SAY(CH_SHULK, 0, "The Bionis still stands. And so does the Mechonis. Neither of them is a god, just the cradle of everything we know."),
    S_SAY(CH_REYN, 1, "And Colony 9's rebuilt! Better than before! Bigger market, too."),
    S_SAY(CH_FIORA, 1, "You're only saying that because of the food."),
    S_SAY(CH_MELIA, 1, "Alcamoth is mending, too. My brother has even asked me to bring Homs delegates to the city."),
    S_SAY(CH_TESS, 1, "Colony 6 is thriving. Pip's workshop is the pride of the colony."),
    S_SAY(CH_PIP, 1, "And I'm training apprentices! Three of them!"),
    S_SAY(CH_SHULK, 0, "Dunban was right. Someone had to finish it. Together."),
    S_SAY(CH_FIORA, 0, "And we did. All of us."),
    S_FADEOUTW(24),
    S_STILL(&still_epilogue),
    S_FADEINW(24),
    S_CAPTION("XENOBLADE GBA", 120),
    S_CAPTION("THANK YOU FOR PLAYING", 160),
    S_FADEOUTW(24),
    S_STILLOFF(),
    S_FADEINW(24),
    BACKMUSIC(),
    S_END()
};
