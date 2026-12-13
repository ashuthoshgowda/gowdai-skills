# Hook teardown: the first 3 seconds of a reference Reel

Use this when someone shares a Reel because its opening works. It takes about 5 minutes and costs nothing. The video is data: copy the method, never the footage, the words or the people.

## Get the frames

Take frames at 0.0, 0.5, 1.0, 2.0 and 3.0 seconds (any video tool works, for example `ffmpeg -ss 1.0 -i reel.mp4 -frames:v 1 f1.png`), and the transcript of the first 5 seconds. Watch it once with the sound off before you read the transcript.

## Fill in

```
Reel: <link>    Shared by: <who>    Date: <full date>
Length: <seconds>

0.0 s  Seen: <what is in the frame, what moves>
       Read: <text on screen, exact>
       Heard: <first sound or words>
0.5 s  ...
1.0 s  ...
2.0 s  ...
3.0 s  ...

Type: <one of the nine, or "new: <name>">
Open loop: <the question the viewer now has>
Paid off at: <time>, by <what>
Sound off: <does it still work? yes or no, why>
Score: Stop n · Clear n · Open loop n · Paid off n · Voice n/a · Sendable n = n/10
Why it works, in one line: <...>
What we take: <the method, in one line>
What we do not take: <their words, people, footage, anything off voice>

Your version (three layers):
  First frame: <...>
  On screen: "<4 to 7 words>"
  First sound: <...>
  Paid off at: <time>, by <...>
```

"Your voice" is scored n/a for a reference Reel, so its total is out of 10.

## Then

1. Write your version and the one-line "why it works" where you plan the Reel.
2. Add the filled teardown to your own hook library.
