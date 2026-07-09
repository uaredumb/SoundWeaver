#!/usr/bin/env python3
"""Build sound-library.json (rich labels) + sounds.inline.js (base64) from the
generated .wav files. Duration is read from the real files so labels never lie."""
import wave, os, json, base64

HERE=os.path.dirname(__file__)
SND=os.path.abspath(os.path.join(HERE,"..","assets","sounds"))
REF=os.path.abspath(os.path.join(HERE,"..","reference"))
ASSETS=os.path.abspath(os.path.join(HERE,"..","assets"))

def dur_ms(path):
    with wave.open(path) as w:
        return round(w.getnframes()/w.getframerate()*1000)

def band(ms):
    if ms<80: return "ultra-short (<80ms)"
    if ms<200: return "short (80-200ms)"
    if ms<500: return "medium (200-500ms)"
    return "long (500-1200ms)"

# id: [category, tone, character, intensity, vol, energy, feeling, best[], avoid[]]
L = {
"click-soft-tap":["click","soft","subtle","low",0.35,"Gentle rounded pad-press, almost no attack.","Reassuring low-key 'I heard you'.",["secondary buttons","list selection","tab switches","general clicks"],["celebrations","destructive actions"]],
"click-crisp-primary":["click","crisp","premium","medium",0.42,"Tight clean transient with a short polished tail.","Confident and high-end.",["primary CTA","hero buttons","Continue/Next","checkout"],["rapid repeats","hover"]],
"click-deep":["click","dark","punchy","medium",0.4,"Low rounded thump with body.","Weighty and substantial.",["large primary buttons","confirm on dark UI","add to cart"],["high-frequency clicks","hover"]],
"tap-ui-tick":["tap","neutral","minimal","barely-there",0.3,"A single dry tick, no resonance.","Neutral micro-feedback.",["keypad","stepper +/-","segmented control","pagination"],["confirmations","errors"]],
"tap-light":["tap","soft","minimal","barely-there",0.28,"Feather-light short blip.","Barely-there touch feedback.",["very frequent taps","inline toggles","chips"],["important actions","errors"]],
"hover-airy-brush":["hover","bright","airy","barely-there",0.2,"Light rising sweep with a soft shimmer.","Delicate anticipation.",["nav hover","card hover","premium sites"],["mobile/touch","dense lists"]],
"hover-soft":["hover","soft","subtle","barely-there",0.18,"Soft short two-partial swell.","A quiet whisper of interactivity.",["menu focus","button hover","subtle UIs"],["mobile/touch","clicks"]],
"toggle-switch-on":["toggle","crisp","tactile","medium",0.4,"Two-stage upward click like a hardware switch.","Satisfying 'it engaged'.",["toggle ON","enable setting","accordion expand"],["turning OFF","errors"]],
"toggle-switch-off":["toggle","muted","tactile","low",0.38,"Lower downward click, mirror of the on-switch.","Calm 'disengaged'.",["toggle OFF","disable setting","accordion collapse"],["turning ON","success"]],
"switch-hard-on":["toggle","crisp","mechanical","medium-high",0.42,"Chunky noisy switch throw with a low tone.","Physical, decisive engage.",["hardware-style toggles","power on","mode switch"],["subtle UIs","high-frequency"]],
"switch-hard-off":["toggle","dark","mechanical","medium",0.4,"Chunky lower switch release.","Physical, decisive disengage.",["hardware-style toggles","power off"],["subtle UIs","success"]],
"checkbox-check":["toggle","bright","clean","low",0.35,"Two quick rising blips.","Crisp 'checked'.",["checkbox on","multi-select add","task done tick"],["errors","unchecking"]],
"checkbox-uncheck":["toggle","neutral","clean","low",0.33,"Two quick falling blips.","Crisp 'unchecked'.",["checkbox off","multi-select remove"],["errors","checking"]],
"select-item":["select","crisp","clean","low",0.35,"Clean two-partial select blip.","Precise 'picked'.",["option select","radio choose","menu item pick"],["hover","errors"]],
"nav-forward":["transition","neutral","clean","low",0.35,"Rising short glide.","Moving forward/deeper.",["next step","forward nav","wizard advance"],["errors","back nav"]],
"nav-back":["transition","neutral","clean","low",0.33,"Falling short glide.","Going back/up.",["back button","previous step","dismiss to parent"],["errors","forward nav"]],
"tab-switch":["select","neutral","clean","low",0.32,"Compact two-partial blip.","Light lateral movement.",["tab change","segment switch","view toggle"],["errors","celebrations"]],
"success-subtle-ping":["success","bright","minimal","low",0.38,"Single clean upward ping (E6+octave).","Quiet positive confirmation.",["autosave","added to cart","copy success","inline save"],["big milestones","errors"]],
"success-warm-chime":["success","warm","premium","medium-high",0.48,"Warm C-E-G rising chime.","Rewarding 'you did it', tasteful.",["form submitted","payment complete","task done","onboarding step"],["high-frequency","minor clicks"]],
"success-celebrate":["success","warm","playful","medium-high",0.5,"Four-note rising major arpeggio.","Joyful celebration.",["milestone reached","signup complete","big win"],["routine actions","errors"]],
"loading-complete-chord":["loading-complete","warm","clean","medium",0.42,"Soft resolving major chord.","Relief and completion.",["long upload done","export finished","sync complete","job done"],["quick actions","high-frequency"]],
"error-soft-thud":["error","dark","subtle","medium",0.4,"Low muted descending double-tone.","Gentle 'that didn't work'.",["form validation fail","invalid input","inline field error"],["success","neutral clicks"]],
"error-sharp-alert":["error","sharp","impactful","high",0.45,"Buzzy tremolo alert tone.","Serious 'stop, wrong'.",["critical error","failed payment","blocked destructive action"],["minor validation","high-frequency"]],
"warning-buzz":["warning","sharp","impactful","medium-high",0.42,"Medium buzzy warning tone.","Caution, attention needed.",["warning banner","risky action prompt","limit reached"],["routine success","clicks"]],
"invalid-thunk":["error","dark","subtle","medium",0.4,"Very low short thunk.","Blunt 'nope'.",["disabled action attempt","invalid drop","boundary hit"],["success","navigation"]],
"notification-gentle-bell":["notification","warm","clean","medium",0.42,"Soft inharmonic bell with smooth tail.","Friendly 'something new'.",["in-app notification","toast appears","background event"],["rapid-fire events","errors"]],
"notification-ding":["notification","bright","clean","medium",0.42,"Bright two-partial ding.","Clear, cheerful alert.",["new alert","reminder fired","standout notification"],["frequent events","errors"]],
"message-incoming-pop":["message","bright","playful","medium",0.4,"Rounded rising bloop.","A chat message landed.",["incoming chat","new comment","presence ping"],["enterprise restraint","sent messages"]],
"message-sent-swish":["message","crisp","clean","low",0.35,"Quick airy outward swish.","'Off it goes'.",["message sent","comment posted","DM dispatched"],["incoming messages","errors"]],
"mention-pop":["message","bright","playful","medium",0.4,"Short rising pop.","'You were mentioned'.",["@mention","reaction to you","direct ping"],["bulk events","errors"]],
"modal-open-rise":["modal-open","warm","clean","low",0.34,"Gentle upward swell.","Something rising into focus.",["modal opens","dialog appears","sheet up"],["closing","high-frequency"]],
"modal-close-fall":["modal-close","muted","clean","low",0.32,"Soft downward settle.","Dismissed and receding.",["modal closes","dialog dismissed","sheet down"],["opening","errors"]],
"drawer-open":["transition","neutral","organic","low",0.32,"Airy slide with a low rising tone.","A panel sliding in.",["side drawer open","nav panel in","filter panel"],["closing","clicks"]],
"drawer-close":["transition","muted","organic","low",0.3,"Airy slide with a low falling tone.","A panel sliding away.",["side drawer close","nav panel out"],["opening","success"]],
"popover-pop":["pop","bright","clean","low",0.35,"Quick rising pop.","A small overlay appears.",["popover open","tooltip appear","context menu"],["closing","errors"]],
"dropdown-open":["pop","neutral","clean","low",0.33,"Short rising blip.","A menu expands.",["dropdown open","combobox expand","select open"],["closing","errors"]],
"transition-smooth-whoosh":["whoosh","neutral","airy","low",0.3,"Soft filtered-noise sweep, rises then settles.","Motion and continuity.",["page/route transition","panel slide-in","carousel advance"],["static clicks","confirmations"]],
"whoosh-short":["whoosh","bright","airy","low",0.32,"Fast noise sweep up then down.","Quick motion accent.",["fast transition","element fly-in","quick slide"],["frequent events","errors"]],
"swipe":["swipe","neutral","clean","low",0.32,"Downward filtered swipe.","A quick swipe gesture.",["swipe action","dismiss card","carousel swipe"],["confirmations","errors"]],
"transition-glide":["transition","warm","clean","low",0.32,"Noise sweep plus a rising tone.","Smooth guided movement.",["route change","step transition","hero reveal"],["clicks","errors"]],
"delete-soft-swipe":["delete","dark","clean","medium",0.4,"Downward swipe with a falling tone.","Something removed, decisive.",["delete list item","remove tag","clear entry","swipe-to-delete"],["adding","success"]],
"trash-crumple":["delete","dark","organic","medium",0.4,"Textured crumple burst.","Trashed / crumpled away.",["move to trash","permanent delete","discard draft"],["adding","success"]],
"coin-collect":["coin","bright","playful","medium-high",0.42,"Bright two-note metallic ring.","Reward earned.",["earn points/XP","reward pickup","currency gained"],["enterprise tone","errors"]],
"coin-double":["coin","bright","playful","medium-high",0.42,"Two coin rings in quick succession.","Bonus / double reward.",["combo reward","bonus points","streak bump"],["serious tone","errors"]],
"xp-up":["coin","bright","playful","medium",0.4,"Fast four-note rising sparkle.","Progress / XP gained.",["XP increase","progress bar fill","tier progress"],["enterprise tone","errors"]],
"confirm-unlock":["unlock","crisp","premium","medium-high",0.45,"Latch noise then a warm resolving tone.","'Access granted'.",["successful login","unlock feature","verification complete","achievement unlock"],["routine clicks","errors"]],
"achievement":["unlock","warm","premium","medium-high",0.5,"Five-note triumphant rising arpeggio.","Big achievement earned.",["badge unlocked","trophy earned","major milestone"],["routine actions","errors"]],
"level-up":["unlock","warm","playful","medium-high",0.5,"Five-note bright ascending run.","Leveling up.",["level up","rank increase","upgrade complete"],["routine actions","errors"]],
"pop-bubble":["pop","bright","playful","medium",0.38,"Round bubble pop with a pitch drop.","Delightful little burst.",["add tag/chip","emoji reaction","element appears"],["enterprise tone","dense repeats"]],
"type-key":["tap","neutral","minimal","barely-there",0.28,"Tiny key-tick with soft noise.","Mechanical keypress feel.",["typing feedback","code editor","terminal input"],["important actions","errors"]],
"refresh":["transition","bright","clean","low",0.35,"Rising sweep-tone.","Refreshed / reloaded.",["pull to refresh","reload data","sync start"],["errors","destructive actions"]],
"disabled-blip":["error","dark","minimal","low",0.32,"Dull low blip.","'Can't do that'.",["disabled control tap","blocked action","no-op feedback"],["success","navigation"]],
}

def main():
    sounds=[]
    for sid,(cat,tone,char,inten,vol,energy,feeling,best,avoid) in L.items():
        path=os.path.join(SND, sid+".wav")
        ms=dur_ms(path)
        sounds.append({
            "id":sid,"file":f"assets/sounds/{sid}.wav","format":"wav",
            "category":cat,"tone":tone,"character":char,
            "durationMs":ms,"durationBand":band(ms),"intensity":inten,
            "energy":energy,"feeling":feeling,
            "bestContexts":best,"avoidContexts":avoid,
            "recommendedVolume":vol,
            "source":"SoundWeaver built-in (pre-rendered WAV)",
            "license":"MIT (bundled, royalty-free)",
        })
    manifest={
        "$schema":"./sound-library.schema.json",
        "manifestVersion":"2.0.0",
        "description":"SoundWeaver real sound-effect library. Entries are REAL, pre-rendered audio files bundled with the skill (assets/sounds/*.wav) and also available inlined as base64 (assets/sounds.inline.js) so they work with zero setup. Swap in recorded CC0 files (Kenney/Material) anytime by replacing the file and updating labels. Labels are the source of truth the AI reasons over -- keep them accurate.",
        "labelingGuide":{
            "purpose":"The AI picks sounds purely from these labels; treat each as a precise verbal description for someone who cannot listen.",
            "requiredFields":["id","file","format","category","tone","character","durationMs","intensity","energy","feeling","bestContexts","avoidContexts","recommendedVolume"],
            "vocabularies":{
                "tone":["soft","sharp","warm","bright","dark","neutral","crisp","muted"],
                "character":["subtle","impactful","clean","premium","minimal","playful","mechanical","organic","digital","tactile","airy","punchy"],
                "intensity":["barely-there","low","medium","medium-high","high"],
            },
            "rules":[
                "Every file must exist on disk (assets/sounds/*.wav) or be present in sounds.inline.js.",
                "Prefer ultra-short/short sounds for high-frequency events (click, hover, tap, toggle).",
                "Fill EVERY required field. A partially-labeled sound is unusable by the AI.",
                "Keep paired sounds symmetric (on/off, open/close, sent/received).",
            ],
        },
        "sounds":sounds,
    }
    with open(os.path.join(REF,"sound-library.json"),"w") as f:
        json.dump(manifest,f,indent=2)

    # inline base64 map
    mime="audio/wav"
    lines=["// AUTO-GENERATED by build_manifest.py -- do not edit by hand.",
           "// Real, pre-rendered UI sound effects inlined as base64 data URIs (self-contained).",
           "export const SOUND_MAP = {"]
    items=[]
    for s in sounds:
        b64=base64.b64encode(open(os.path.join(SND, s["id"]+".wav"),"rb").read()).decode()
        items.append(f'  "{s["id"]}": "data:{mime};base64,{b64}"')
    lines.append(",\n".join(items)); lines.append("};")
    lines.append("")
    vol_items=[f'  "{s2["id"]}": {s2["recommendedVolume"]}' for s2 in sounds]
    lines.append("// Per-sound default volumes (from manifest recommendedVolume).")
    lines.append("export const VOLUME_MAP = {")
    lines.append(",\n".join(vol_items))
    lines.append("};")
    lines.append("")
    lines.append("export default SOUND_MAP;")
    with open(os.path.join(ASSETS,"sounds.inline.js"),"w") as f:
        f.write("\n".join(lines)+"\n")
    print(f"manifest: {len(sounds)} sounds; inline map written ({os.path.getsize(os.path.join(ASSETS,'sounds.inline.js'))//1024} KB)")

if __name__=="__main__":
    main()
