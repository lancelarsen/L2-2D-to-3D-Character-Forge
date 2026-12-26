---
name: l2-voice-acting
description: Cast and direct spoken character dialogue. Use for voice auditions, saved character voices, emotional delivery, intonation, pacing, pronunciation, alternate reads and timing speech to player actions. For input recognition or microphone setup, use the project's input workflow.
---

# Voice Acting

## Keep the Character Recognizable

Start with the player's last action, who can hear the speaker and what the speaker wants to happen next. Preserve the requested words and language. For a script or advice request, deliver the text. For a recording, follow the available speech tool's voice, consent, recovery and delivery instructions. With Sound, read the generate-audio skill and its speech guide.

- **Established character.** Find the private character folder. Read `voice.json`, the acting notes and the selected audition or approved dialogue script. Check the exact voice ID and play the original reference. A nickname or audition number alone can select the wrong speaker. Resolve conflicts before rendering. Keep the approved voice when the user changes the delivery.
- **Open role.** Compare distinct eligible voices on one representative line at similar listening levels. Include a change of thought and a difficult name if appropriate. Keep the wording, direction, distance and time budget comparable. Number the options and leave room for the last syllable. For an eight-voice reel, eight-second starts work only if every read fits. Let the user choose.
- **Save a choice.** In the character's own records, link the role, exact voice ID, provider, approved audition, reference audio and optional checksum. Keep a reusable performance guide. Track delivery experiments separately from the approved speaker. A selected catalog voice can be reused directly. Get authorization before creating a new private voice.

## Direct the Change of Thought

Give the actor something to react to. Imagine the apprentice's fingers trembling as the flame flickers. The flame steadies and the teacher sees an opening. Translate those events into audible choices.

| Intention | Direction to Try |
|---|---|
| Calm a worried student | Ease the first consonant, slow down and let the pitch settle on the reassurance. Leave space to breathe. |
| Show pride or delight | Let a smile appear when the player succeeds. Lift one word and let the following phrase move faster. |
| Show surprise or amusement | Break the expected rhythm. Take a small breath before the discovery or let the joke land quietly on its last word. |
| Lose patience | Shorten the lead-in and sharpen one consonant. Keep the actual instruction clear. |
| Warn of danger or show anger | Decide how far the warning must carry. Reserve the strongest stress for the action the listener needs to take. |
| Give a confident command | Keep the voice supported and close. Lift the cue, connect the quick words in one breath and land on a clear final consonant. |

Choose a few cues that fit this speaker. Read the line for rhythm. Pick the word that changes the listener's behavior. Mark where pitch turns, which syllable stretches and what the speaker is waiting for. Avoid giving every word equal weight.

For a read **between two examples**, listen to both at similar levels. Identify what stays fixed and where they diverge. Choose separately how fast the words move, how far the voice carries and how sharply pitch changes. A louder whisper still sounds whispered. Record a connected performance at the intended effort. Avoid blending overlapping dialogue or averaging waveforms.

### From Reassurance to Command

> Keep her straight. Easy. Now turn her into the wind!

The student has the helm. Keep the reassuring opening. Wait one beat for the sails to fill. Lift "Now" as the pupil succeeds. Connect "turn her into the" in one breath, stress "wind" with controlled force and let the D finish. For a read between a confidential aside and a shouted order, aim the instruction at a student a few steps away.

## Record and Time the Line

With Sound, use the approved `voice_id` with `extend_audio` for a fresh reading. Use the matching continuation only for a true continuation. Describe the situation, delivery and microphone perspective in the caption. Let the voice reference supply identity. Record each speaker dry and separately.

Keep exact dialogue outside brackets and brief playable cues inside. Use timed rows at changes of intention. Give connected words room in the same row. Reserve breath and decay at either end. Save the request beside each source take, including voice, timings and seed when used. Keep the complete WAV and its matching private continuation file together. Preserve originals when editing.

For a Forge character with a saved voice and timed script, run this optional check from the Forge checkout before recording. It compares the voice ID, verifies the reference checksum when supplied and checks cue order. Use `--line` to compare every take to one exact line. Omit it for a batch of different lines by the same speaker. Reported gaps describe the plan. Listen to the result to find the actual pauses.

```sh
python scripts/voice_check.py voice/voice.json voice/scene/script.json --line "Keep her straight. Easy. Now turn her into the wind!"
```

For an interactive lesson, separate the instruction, wait and response. Let the player's confirmed action trigger the next cue. Check delayed, missed and repeated inputs for interruptions or premature praise. For a fixed animation, align to the visible event and measure the spoken onset in the final audio. Hand the edited timings to character animation for mouth, eyes, breath and gesture. Recheck sync after any cut. Keep a voice-only request scoped to audio.

## Listen and Correct

1. Listen without visuals. Describe what the speaker noticed and when. Compare with the approved voice and the requested intensity. Check every word, name, breath, join and ending. Replay the hardest phrase at normal speed.
2. Diagnose the first miss. A flat line may need one turn in pitch or a different stress. For shouting from the first word, localize the urgency to the release. For a disappearing whisper, move the listener a little farther away. For rushed endings, clear space before the final thought and after the consonant.
3. Trim silence or adjust a pause on a copy. If the delivery itself missed, change the direction within the audio tool's correction limits. Reuse a good opening only if it fits naturally. Match tone, noise and breath across edits. Never replace an uncertain or blocked generation.
4. For a comparison, play the changed phrase from each reading back to back, then play the whole line. Check that the same person seems to be speaking on both sides of an edit. Match listening levels while preserving the contrast within a take. Pitch and loudness measurements can locate a change. Judge its emotional effect by ear.
5. Listen through the final export. Check distortion, silence, duration and playback in each delivered format. Verify the full scene only when requested and available. Call out uncertain words, timing or untested sync.

Keep the final recording, source takes, request and edit notes with the character. Explain what changed and which performance remains proposed. Share the requested audio and keep provider receipts, continuation files and private character records out of the shared skill.

## Finish Each Character Turn

Follow the user's standing GitHub and private character backup instructions when configured. Respect local-only requests. Verify the relevant checks, review and commit only the authorized changes and confirm the remote commits. Verify backups before cleaning up this turn's disposable files. Preserve originals and other work.
