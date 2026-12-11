// 9 Dec 11:05: the whole machine must parse (a missing brace once slipped through)
try { new (require("vm").Script)("(async () => {\n" + require("fs").readFileSync("db/tools/alt_machine.js", "utf8") + "\n})"); } catch (e) { console.log("THE MACHINE DOES NOT PARSE: " + e.message); process.exit(1); }
let src = require("fs").readFileSync("db/tools/alt_machine.js", "utf8"); src = src.slice(src.indexOf("  // 9 Dec 01:15"), src.indexOf("  let frame"));
eval(src.replace(/^\s*const /gm, "var "));
const T = [
 ["charizard-ex-ex-firered-leafgreen-holo-105","2004 Pokemon Ex Fire Red and Leaf Green Holo Charizard Ex #105",1],   // 12 Dec 01:10: owner "correct all the names"
 ["charizard-ex-ex-firered-leafgreen-holo-105","2004 Pokemon Ex Fire Red and Leaf Green Holo Charizard Ex #106",0],   // 12 Dec 01:10: owner "correct all the names"
 ["crystal-crobat-skyridge-holo-147","2003 Pokemon Skyridge Holo Crobat #147",1],   // 12 Dec 01:10: owner "correct all the names"
 ["ditto-bulbasaur-ex-delta-species-reverse-holo-36","2005 Pokemon Ex Delta Species Reverse Holo Ditto #36",1],   // 12 Dec 01:10: owner "correct all the names"
 ["ditto-bulbasaur-ex-delta-species-reverse-holo-36","2005 Pokemon Ex Delta Species Holo Ditto #36",0],   // 12 Dec 01:10: owner "correct all the names"
 ["rocket-s-entei-japanese-vs-series-holo-95","2001 Pokemon Vs Japanese 1st Edition Holo Rocket's Entei #095",1],   // 12 Dec 01:10: owner "correct all the names"
 ["infernape-lv-x-diamond-pearl-black-star-promo-10","2007 Pokemon Diamond and Pearl Black Star Promo Holo Infernape Lv X #DP10",1],   // 12 Dec 01:10: owner "correct all the names"
 ["infernape-lv-x-diamond-pearl-black-star-promo-10","2007 Pokemon Diamond and Pearl Black Star Promo Holo Infernape Lv X #DP11",0],   // 12 Dec 01:10: owner "correct all the names"
 ["the-last-cave-cerulean-japanese-vending-series-3","1998 Pokemon Vending Series 3 Japanese the Last Cave Cerulean #5",1],   // 12 Dec 01:10: owner "correct all the names"
 ["lugia-v-sp-324-get-challenge-jp","2022 Pokemon Promo Lugia Get Challenge Japanese Lugia V #324/S-P",1],   // 12 Dec 01:10: owner "correct all the names"
 ["steves-beldum-sv-black-star-promo-207-holo","2025 Pokemon Black Star Promos Steven Rival Battle Deck Steven's Beldum #207",1],   // 12 Dec 01:10: owner "correct all the names"
 ["espeon-vmax-japanese-eevee-heroes-set-promo-189-s-p","2021 Pokemon Sword and Shield Japanese Heroes Eeveelution Set Espeon Vmax #189",1],   // 12 Dec 01:10: owner "correct all the names"
 ["mew-japanese-base-expansion-pack-1st-edition-87","2001 Pokemon Expedition Japanese Holo Mew #87",0],   // 12 Dec 01:10: owner "correct all the names"
 ["blaziken-ex-holon-phantoms-reverse-holo-20","2006 Pokemon Ex Holon Phantoms Holo Blaziken #20",0],   // 12 Dec 01:10: owner "correct all the names"
 ["charizard-v-japanese-shiny-star-v-ssr-307","2020 Pokemon Sword and Shield Shiny Star V Japanese Charizard V #307",1],   // 11 Dec: name-test clean-up
 ["ho-oh-legend-heartgold-soulsilver-111-top-half-holo","2010 Pokemon Heartgold Soulsilver Hooh Legend #111",1],
 ["ho-oh-legend-heartgold-soulsilver-111-top-half-holo","2010 Heartgold & Soulsilver Spanish Top Half Ho-Oh Legend #111",0],
 ["ho-oh-legend-heartgold-soulsilver-111-top-half-holo","2010 Pokemon Heartgold Soulsilver Hooh Legend #112",0],
 ["ivy-pikachu-corocoro-comics-promo-glossy-025","1996 Pokemon Corocoro Comics Promo Japanese Glossy Pikachu #25",1],
 ["carnivine-pop-series-8-reverse-holo-7","2008 Pokemon Pop Series 8 Carnivine-Holo #7",0],
 ["chimchar-pop-series-6-holo-14","2007 Pokemon Organized Play Series 6 Chimchar #14B",0],
 ["arceus-vstar-japanese-star-birth-gold-ur-125","2022 Star Pokemon Sword and Shield Birth Japanese Arceus Vstar #125",1],   // 17:15 shift fail list
 ["espeon-japanese-diamond-pearl-dawn-dash-1st-edition-holo-163","2007 Dawn Dash - Dp4 Japanese 1st Edition Espeon",1],
 ["espeon-japanese-diamond-pearl-dawn-dash-1st-edition-holo-163","2007 Pokemon Diamond and Pearl Dawn Dash Japanese Espeon #NoNum",0],   // 9 Dec 15:55: the 17-card check
 ["dark-ampharos-japanese-neo-destiny-holo-181","2001 Pokemon Darknes and To Light Japanese Holo Dark Ampharos #181",1],
 ["butterfree-japanese-southern-islands-12","1999 Pokemon Southern Islands Promo Japanese Rainbow Island Butterfree #012",1],
 ["aggron-ex-ex-crystal-guardians-holo-89","2006 Pokemon Ex Crystal Guardians Holo Aggron Ex #89",1],
 ["ampharos-japanese-diamond-pearl-shining-darkness-1st-edition-holo-209","2007 Pokemon Japanese Diamond and Pearl Shining Darkness Holo 1st Edition Ampharos #209",1],
 ["arbok-great-encounters-reverse-holo-33","2008 Pokemon Diamond and Pearl Great Encounters Reverse Holo Arbok #33",1],
 ["abra-japanese-topsun-blue-back","1995 Pokemon Topsun Blue Backs Abra",1],   // 9 Dec 11:00: names Alt showed in the set-name check
 ["abra-japanese-topsun-green-back-63","1997 Pokemon Topsun Green Backs Abra #63",1],
 ["abra-japanese-topsun-green-back-63","1995 Pokemon Topsun Blue Backs Abra #63",0],
 ["aerodactyl-japanese-neo-revelation-holo-142","2000 Pokemon Neo 3 Awakening Legends Japanese Holo Aerodactyl #142",1],
 ["ampharos-japanese-neo-genesis-holo-181","2000 Pokemon Neo 1 Gold Silver To A New World Japanese Holo Ampharos #181",1],
 ["ampharos-japanese-neo-genesis-holo-181","2000 Pokemon Neo 3 Awakening Legends Japanese Holo Ampharos #181",0],
 ["alakazam-bandai-carddass-vending-1996-green-prism-65","1996 Pokemon Bandai Carddass Japanese Green Prism Alakazam #65",1,"1996 Pokemon Japanese Bandai Carddass Vending Green Prism Alakazam #065"],
 ["alakazam-bandai-carddass-vending-1996-green-prism-65","1996 Pokemon Bandai Carddass Japanese Red Prism Alakazam #65",0,"1996 Pokemon Japanese Bandai Carddass Vending Green Prism Alakazam #065"],
 ["alolan-ninetales-gx-hidden-fates-shiny-vault-sv53","2019 Pokemon Sun and Moon Hidden Fates Alolan Ninetales Gx #SV53",1],
 ["ampharos-pop-series-7-holo-1","2008 Pokemon Organized Play Series 7 Holo Ampharos #1",1],
 ["ampharos-pop-series-7-holo-1","2008 Pokemon Organized Play Series 8 Holo Ampharos #1",0],
 ["espeon-japanese-diamond-pearl-dawn-dash-1st-edition-holo-163","2020 Panini Prizm Joe Burrow #307",0],
 ["dark-charizard-team-rocket-1st-edition-holo-4","2000 Pokemon Rocket 1st Edition Holo Dark Charizard #4",1],   // 9 Dec 09:31: Alt calls Team Rocket just "Rocket"
 ["dark-weezing-team-rocket-unlimited-holo-14","2000 Pokemon Rocket Holo Dark Weezing #14",1],
 ["dark-weezing-team-rocket-unlimited-holo-14","2000 Pokemon Rocket 1st Edition Holo Dark Weezing #14",0],
 ["mewtwo-ex-ur-japanese-glory-of-team-rocket-130","2025 Pokemon Japanese Glory of Team Rocket Ultra Rare Team Rocket's Mewtwo ex #130",1],
 ["nidoking-ex-sar-japanese-glory-of-team-rocket-126","2025 Pokemon Japanese Glory of Team Rocket Special Art Rare Team Rocket's Nidoking ex #126",1],
 ["meganium-expedition-reverse-holo-53","2002 Pokemon Expedition Reverse Holo Meganium #53",1],
 ["dragonite-expedition-reverse-holo-9","2002 Pokemon Expedition Reverse Holofoil Dragonite #9",1],
 ["dragonite-expedition-reverse-holo-9","2002 Pokemon Expedition Holo Dragonite #9",0],
 ["dragonite-expedition-reverse-holo-9","2002 Pokemon Expedition Reverse Holo Dragonite #43",0],
 ["magneton-aquapolis-holo-h16","2003 Pokemon Aquapolis Holo Magneton #H16",1],
 ["magneton-aquapolis-holo-h16","2003 Pokemon Aquapolis Magneton #22",0],
 ["rayquaza-japanese-clash-of-the-blue-sky-gold-star-1st-edition-067","2004 Pokemon Clash of the Blue Sky Gold Star Japanese 1st Edition Holo Rayquaza #067",1],
 ["charizard-ex-sv-black-star-promo-161-holo","2024 Pokemon Scarlet and Violet Black Star Promo Super Premium Collection Charizard Ex #161",1],
 ["yokohama-pikachu-sm-promo-center-281","2018 Pokemon Sun and Moon Promo Japanese Pokemon Center Yokohama Special Box Yokohama's Pikachu #281SMP",1,"2018 Pokemon Japanese Sun & Moon Promo Center Yokohama's Pikachu #281"],
 ["espeon-neo-discovery-1st-edition-holo-1","2001 Pokemon Neo Discovery 1st Edition Holo Espeon #1",1],
 ["espeon-neo-discovery-1st-edition-holo-1","2001 Pokemon Neo Discovery Holo Espeon #1",0],
 ["dewgong-japanese-vending-series-2-87","1998 Pokemon Quick Starters Red Japanese Dewgong #87",1],
 ["flareon-ex-delta-species-reverse-holo-5","2005 Pokemon Ex Delta Species Reverse Holo Flareon #5",1],
 ["flareon-ex-delta-species-reverse-holo-5","2005 Pokemon Ex Delta Species Holo Flareon #5",0],
 ["mesprit-lv-x-japanese-diamond-pearl-cry-from-the-mysterious-1st-edition-holo","2008 Pokemon Cry From the Mysterious Japanese 1st Edition Holo Mesprit Lv X #NoNum",1],
 ["blastoise-japanese-diamond-pearl-shining-darkness-1st-edition-holo","2007 Pokemon Diamond and Pearl Shining Darkness Japanese 1st Edition Holo Blastoise #9",1],
 ["shining-noctowl-neo-destiny-unlimited-holo-110","2002 Pokemon Neo Destiny Shining Noctowl #110",1],
 ["wallys-compassion-sar-japanese-mega-symphonia-91","2025 Pokemon Mega Mega Symphonia Japanese Special Art Rare Wally's Compassion #091",1],
 ["magneton-base-set-unlimited-holo-9","1999 Pokemon Game Holo Magneton #9",1],
 ["charizard-base-set-1st-edition-holo-4","1999 Pokemon Base Set 1st Edition Holo Charizard #4",1],
 ["charizard-base-set-1st-edition-holo-4","1999 Pokemon Game 1st Edition Grey Stamp Holo Charizard #4",0],
 ["charizard-base-set-unlimited-holo-4","2000 Pokemon Base Set 2 Holo Charizard #4",0],
 ["charizard-base-set-2-holo-4","2000 Pokemon Base Set 2 Holo Charizard #4",1],
 ["charizard-base-set-2-holo-4","1999 Pokemon Game Holo Charizard #4",0],
 ["butterfree-japanese-jungle-12","1997 Pokémon Jungle Japanese Butterfree",1],
 ["poke-ball-japanese-jungle","1997 Pokemon Jungle Japanese Poké Ball",1],
 ["dark-blastoise-japanese-rocket-9-holo","1997 Pokemon Team Rocket Japanese Holo Dark Blastoise #009",1],
 ["dark-blastoise-team-rocket-unlimited-holo-3","2000 Pokemon Team Rocket Holo Dark Blastoise #3",1],
 ["dark-blastoise-team-rocket-unlimited-holo-3","2000 Pokemon Team Rocket 1st Edition Holo Dark Blastoise #3",0],
 ["dark-electrode-ex-team-rocket-returns-holo-4","2004 Pokemon Ex Team Rocket Returns Holo Dark Electrode #4",1],
 ["mew-base-set-promo-8","1999 Pokemon Promo Mewtwo #8",0],
 ["blaine-s-moltres-gym-heroes-1st-edition-holo-1","2000 Pokemon Gym Heroes 1st Edition Holo Blaine's Moltres #1",1],
 ["eevee-japanese-jungle-133","1997 Pokémon Jungle Japanese Eevee",1],
 ["charizard-japanese-base-set-no-rarity-6-holo","1996 Pokemon Japanese Base Set No Rarity Symbol Holo Charizard #6",1],
 ["charizard-japanese-base-set-6-holo","1996 Pokemon Japanese Base Set No Rarity Symbol Holo Charizard #6",0],
 ["machamp-japanese-diamond-pearl-space-time-creation-1st-edition-holo-74","2007 Pokemon Space Time Creation Japanese Holo Machamp #74",0],
 ["treecko-japanese-rocket-gang-strikes-back-gold-star-1st-edition-011","2004 Pokemon Rocket Gang Strikes Back Japanese 1st Edition Holo Treecko Gold Star #011",1],
 ["dark-slowbro-japanese-rocket-80-holo","1997 Pokemon Team Rocket Japanese Holo Dark Slowbro #80",1],
 ["giovanni-s-persian-gym-challenge-unlimited-holo-8","2000 Pokemon Gym Challenge Holo Giovanni's Persian #8",1],
 ["venusaur-base-set-shadowless-holo-15","1999 Pokemon Game Shadowless Holo Venusaur #15",1],
 ["venusaur-base-set-shadowless-holo-15","1999 Pokemon Base Set Holo Venusaur #15",0],
 ["drowzee-japanese-base-set-no-rarity-96","1996 Pokemon Basic Japanese No Rarity Symbol Drowzee #096",1],
 ["charizard-japanese-dragon-frontiers-gold-star-1st-edition-052","2006 Pokemon Ex Dragon Frontiers Japanese 1st Edition Gold Star Holo Charizard #052",1],
 ["poliwrath-base-set-1st-edition-holo-13","1999 Pokemon Base Set Spanish 1st Edition Holo Poliwrath #13",0],
 ["poliwrath-base-set-1st-edition-holo-13","1999 Pokemon Base Set 1st Edition Holo Poliwrath #13",1],
 ["eevee-wizards-black-star-promo-11-holo","2000 Pokemon Black Star Promo Pokemon League Eevee #11",1],
 ["jolteon-v-japanese-eevee-heroes-alt-art-079","2021 Pokemon Sword and Shield Eevee Heroes Japanese Jolteon V #079",1],
 ["cool-porygon-wizards-black-star-promo-15-holo","2000 Pokemon Wizards of the Coast Black Star Promo Pokemon Stadium Battle Set Holo Cool Porygon #15",1],
 ["charmander-sv-black-star-promo-044-holo","2023 Pokemon Scarlet and Violet Black Star Promo Obsidian Flames Pokemon Center Elite Trainer Box Charmander #044",1],
 ["volcanion-ex-journey-together-special-illustration-rare-182","2025 Pokemon Scarlet and Violet Journey Together Special Illustration Rare Volcanion Ex #182",1],
 ["cassiopeia-shrouded-fable-special-illustration-rare-094","2024 Pokemon Shrouded Fable Special Illustration Rare Cassiopeia #94",1],
 ["articuno-skyridge-holo-h3","2003 Pokemon Skyridge Holo Articuno #H3",1],
 ["flareon-gold-star-ex-power-keepers-holo-100","2007 Pokemon Ex Power Keepers Gold Star Holo Flareon #100",1],
 ["shuppet-ex-crystal-guardians-reverse-holo-40","2006 Pokemon Ex Crystal Guardians Reverse Holo Shuppet #40",1],
 ["whismur-ex-crystal-guardians-reverse-holo-69","2006 Pokemon Ex Crystal Guardians Reverse Holo Whismur #69",1],
];
let bad = 0; for (const [id, nm, exp, on] of T) { const r = matches(nm, { id }, want(id, on || "")) ? 1 : 0; if (r !== exp) { bad++; console.log("WRONG", exp ? "should match" : "should NOT match", id, "|", nm, JSON.stringify(want(id).words)); } }
console.log(T.length, "tests,", bad, "wrong");
