-- Set @vigil_helm_action to 'apply' or 'rollback' in a fresh session.
-- Apply with the game stopped. Before reopening only, the inverse is safe.
-- 990500 is a fixed quest reward. Keep its identity and every owner's instance.
DELIMITER //
BEGIN NOT ATOMIC
    DECLARE want_ascended BOOLEAN;
    DECLARE original_row BOOLEAN;
    DECLARE ascended_row BOOLEAN;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    IF @vigil_helm_action IS NULL OR BINARY @vigil_helm_action NOT IN ('apply','rollback') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Set vigil_helm_action explicitly';
    END IF;
    SET want_ascended = @vigil_helm_action = 'apply';
    START TRANSACTION;
    IF NOT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema=DATABASE()
                   AND table_name='items' AND engine='InnoDB')
       OR EXISTS (SELECT 1 FROM information_schema.triggers WHERE trigger_schema=DATABASE()
                  AND event_object_table='items') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected item storage';
    END IF;
    IF want_ascended AND NOT EXISTS (SELECT 1 FROM spells_new WHERE id=9 AND name='Superior Healing'
        AND goodEffect=1 AND targettype=5 AND buffduration=0 AND effectid1=0
        AND effect_base_value1=200 AND formula1=10 AND max1=600 AND effectid2=254) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Superior Healing drift';
    END IF;
    FOR pass IN 1..2 DO
        SELECT (BINARY Name='Winged Helm of the Dawn' AND
                (ac,hp,mana,asta,awis,mr,fr,cr)=(18,25,25,5,7,10,5,5) AND
                (heroic_sta,heroic_wis,heroic_mr,heroic_fr,heroic_cr)=(0,0,0,0,0) AND
                (augslot1type,augslot2type,augslot3type)=(0,0,0) AND
                (clickeffect,clicktype,clicklevel2,casttime,maxcharges,recastdelay,recasttype)=(-1,0,0,0,0,0,0)),
               (BINARY Name='Winged Helm of the Dawn (Ascended)' AND
                (ac,hp,mana,asta,awis,mr,fr,cr)=(36,50,50,10,14,20,10,10) AND
                (heroic_sta,heroic_wis,heroic_mr,heroic_fr,heroic_cr)=(3,4,5,3,3) AND
                (augslot1type,augslot2type,augslot3type)=(7,21,22) AND
                (clickeffect,clicktype,clicklevel2,casttime,maxcharges,recastdelay,recasttype)=(9,4,50,1000,-1,300,-1))
        INTO original_row,ascended_row
        FROM items WHERE id=990500 AND source='NIGHTCAP_CUSTOM' AND lore='Winged Helm of the Dawn'
            AND (itemclass,itemtype,classes,races,slots,material,icon,magic,nodrop)=(0,10,4,4095,4,90,746,1,0)
            AND (stackable,clicklevel,casttime_,augslot4type,augslot5type,augslot6type)=(0,0,0,0,0,0)
            AND (augslot1visible,augslot2visible,augslot3visible)=(1,1,1)
            AND (proceffect,worneffect,focuseffect,scrolleffect,bardeffect)=(-1,-1,-1,-1,-1)
        FOR UPDATE;
        IF NOT COALESCE(original_row OR ascended_row,0) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Vigil helmet definition';
        END IF;
        IF pass=2 THEN
            IF ascended_row<>want_ascended THEN
                SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Vigil helmet postcondition failed';
            END IF;
        ELSEIF ascended_row<>want_ascended THEN
            UPDATE items SET
                Name=IF(want_ascended,'Winged Helm of the Dawn (Ascended)','Winged Helm of the Dawn'),
                ac=IF(want_ascended,36,18), hp=IF(want_ascended,50,25), mana=IF(want_ascended,50,25),
                asta=IF(want_ascended,10,5), awis=IF(want_ascended,14,7),
                mr=IF(want_ascended,20,10), fr=IF(want_ascended,10,5), cr=IF(want_ascended,10,5),
                heroic_sta=3*want_ascended, heroic_wis=4*want_ascended, heroic_mr=5*want_ascended,
                heroic_fr=3*want_ascended, heroic_cr=3*want_ascended,
                augslot1type=7*want_ascended, augslot2type=21*want_ascended, augslot3type=22*want_ascended,
                clickeffect=IF(want_ascended,9,-1), clicktype=4*want_ascended, clicklevel2=50*want_ascended,
                casttime=1000*want_ascended, maxcharges=-want_ascended,
                recastdelay=300*want_ascended, recasttype=-want_ascended
            WHERE id=990500;
            SET original_row=NULL, ascended_row=NULL;
        END IF;
    END FOR;
    COMMIT;
END //
DELIMITER ;
