sub EVENT_SAY { plugin::dock_translocator($client, $npc, $text); }

# Numeric scripts take priority over the stock name. Keep Kurione's existing
# Joshel's Bandana turn-in, experience and return of unused items.
sub EVENT_ITEM {
    if (plugin::check_handin(\%itemcount, 60333 => 1)) {
        quest::say('Thanks for checking on Joshel. I am glad he is doing well.');
        quest::exp(1);
        quest::ding();
    }
    plugin::return_items(\%itemcount);
}
1;
