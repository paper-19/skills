# Privacy

From HIG → Foundations → Privacy, paraphrased.

People expect apps to protect their privacy. Be transparent about what you
need, and protect what you're given.

## Best practices

- **Ask only for what a feature needs,** and only when people show interest
  in it. Make requests as specific as possible.
- **Be transparent** about how data is collected and used. Respect Hide My
  Email, Mail Privacy Protection and app-tracking obligations.
- **Process on the device** where possible.
- **Use the system's protections** and security best practices.

## Requesting permission

Permission is needed for:
- personal data (location, health, finances, contacts);
- user content (mail, messages, calendars, photos, audio and video);
- protected resources (Bluetooth, local network, Wi-Fi, home);
- the camera and microphone;
- ARKit data;
- the advertising identifier.

- **Request when the feature needs it,** not at launch, unless the app can't
  work without it (a navigation app needs location from the start).
- **The purpose string** is one brief, complete, **active** sentence in
  sentence case, ending with a period, saying how and why.
  - Good: "The app records during the night to detect snoring sounds."
  - Bad: "Microphone access is needed for a better experience." (passive and vague)
  - Bad: "Turn on microphone access." (gives no reason)
- **A pre-alert screen** (only if context isn't enough): one button that
  clearly opens the system alert, titled "Continue" or "Next", **never
  "Allow"**. No other actions, and no way to skip the alert.
- **Tracking:** show the system alert before collecting any tracking data.
  Never put a misleading screen before it: no incentives, no fake requests,
  no pictures of the alert, no annotations around it.
- **Location button** (iOS, iPadOS, watchOS): one-time, in-context
  permission. Its style can be customised within limits, and its text must
  fit at every size and in every language.

## Protecting data

- Prefer passkeys. If passwords stay, add two-factor authentication. Use
  biometrics to protect sessions that stay signed in.
- Keep secrets in the **Keychain**, never in plain-text files.
- Don't invent authentication schemes. Use passkeys, Sign in with Apple and
  Password AutoFill.

## macOS

- **Sign with Developer ID** when distributing outside the App Store.
- **Use the App Sandbox** (required on the Mac App Store).
- **Don't assume who's signed in:** with fast user switching, several people
  can be active on one Mac.

## Applying it to an app

- **Keep personal data on the device** (location, files, usage) unless a
  feature needs to send it and says so.
- **Outbound network requests** (updates, reference data, telemetry) send
  nothing personal, and each has a reason the person can see.
- **Files the app writes** (exports, recordings, caches people care about)
  go in folders the person chose.

Any new outbound request needs a visible reason and no personal details.
