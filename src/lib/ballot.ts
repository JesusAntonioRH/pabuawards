export const BALLOT_KEY = "pabu-ballot-2026";
export const DEVICE_KEY = "pabu-device-2026";

export function deviceId() {
  let id = localStorage.getItem(DEVICE_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(DEVICE_KEY, id);
  }
  return id;
}

export type BallotChoice = {
  id: string;
  title: string;
};

export type Ballot = Record<string, BallotChoice>;

export function readBallot(): Ballot {
  try {
    const raw = localStorage.getItem(BALLOT_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw) as Ballot;
    return parsed && typeof parsed === "object" ? parsed : {};
  } catch {
    return {};
  }
}

export function writeChoice(slug: string, choice: BallotChoice) {
  const ballot = readBallot();
  ballot[slug] = choice;
  localStorage.setItem(BALLOT_KEY, JSON.stringify(ballot));
}
