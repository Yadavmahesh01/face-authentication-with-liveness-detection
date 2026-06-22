import random
import uuid


class ChallengeManager:

    def __init__(self):

        self.active_challenges = {}

        self.challenges = [
            "BLINK",
            "SMILE",
            "TURN_LEFT",
            "TURN_RIGHT",
            "NOD"
        ]

    def create_challenge(self):

        challenge = random.choice(
            self.challenges
        )

        challenge_id = str(
            uuid.uuid4()
        )

        self.active_challenges[
            challenge_id
        ] = challenge

        print(
            "CREATED:",
            challenge_id,
            challenge
        )

        return {
            "challenge_id": challenge_id,
            "challenge": challenge
        }

    def verify_challenge(
        self,
        challenge_id,
        challenge
    ):

        stored = (
            self.active_challenges.get(
                challenge_id
            )
        )

        print(
            "VERIFYING:",
            challenge_id,
            challenge
        )

        print(
            "STORED:",
            stored
        )

        if stored is None:

            return False

        return stored == challenge

    def remove_challenge(
        self,
        challenge_id
    ):

        self.active_challenges.pop(
            challenge_id,
            None
        )

        print(
            "REMOVED:",
            challenge_id
        )

    def create_three_challenges(self):

        challenge_id = str(
        uuid.uuid4()
    )

        selected = random.sample(
        self.challenges,
        3
    )

        self.active_challenges[
        challenge_id
    ] = selected

        return {

        "challenge_id":
        challenge_id,

        "challenges":
        selected
    }
    def get_three_challenges(self):

        return random.sample(
        self.challenges,
        3
    )    