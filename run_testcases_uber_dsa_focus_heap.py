from uber import UberAppFocused
import builtins

# --- Helper class to fake user input ---
class InputMocker:
    def __init__(self, inputs):
        self.inputs = inputs
        self.index = 0

    def __call__(self, prompt=""):
        if self.index < len(self.inputs):
            val = self.inputs[self.index]
            print(f"{prompt}{val}")  # show both prompt and simulated input
            self.index += 1
            return val
        else:
            raise Exception("No more mocked inputs left!")

# --- Main runner ---
def run_all_features():
    app = UberAppFocused()
    print("\n===== AUTOMATED FEATURE TEST RUN =====\n")

    # 1️⃣ User Profile Management: Add, Update, Search
    print("\n--- User Profile Management ---")
    builtins.input = InputMocker(["1", "101", "Alice"])  # Add
    app.user_profile()
    builtins.input = InputMocker(["2", "101", "Alicia"])  # Update
    app.user_profile()
    builtins.input = InputMocker(["3", "101"])  # Search
    app.user_profile()

    # 2️⃣ Register Driver
    print("\n--- Register Driver ---")
    builtins.input = InputMocker(["201", "Bob", "10 20"])
    app.register_driver()

    # 3️⃣ Go Online
    print("\n--- Go Online ---")
    builtins.input = InputMocker(["1", "201"])
    app.go_online_offline()

    # 4️⃣ Driver Ratings
    print("\n--- Driver Ratings ---")
    builtins.input = InputMocker(["1", "201", "4.8"])  # Add rating
    app.driver_ratings_feature()
    builtins.input = InputMocker(["2", "1"])  # View top-K
    app.driver_ratings_feature()

    # 5️⃣ Nearest Driver Matching
    print("\n--- Nearest Driver Matching ---")
    builtins.input = InputMocker(["9 18"])
    app.nearest_driver_matching()

    # 6️⃣ Ride Request & Assignment
    print("\n--- Ride Request and Assignment ---")
    builtins.input = InputMocker(["101", "9 18"])
    app.request_and_assign()

    # 7️⃣ Cancellation Handling
    print("\n--- Cancellation Handling ---")
    app.cancellation_handling()

    # 8️⃣ Surge Pricing Trigger
    print("\n--- Surge Pricing Trigger ---")
    builtins.input = InputMocker(["10 20", "5"])
    app.surge_pricing_trigger()

    # 9️⃣ Ride Details
    print("\n--- Ride Details ---")
    # pick any existing ride id from history
    all_keys = []
    node = app.ride_history.root
    if hasattr(node, "keys"):
        all_keys = node.keys
    if all_keys:
        rid = all_keys[0]
        builtins.input = InputMocker([str(rid)])
        app.ride_details_view()
    else:
        print("No rides found to view.")

    # 🔟 Go Offline
    print("\n--- Go Offline ---")
    builtins.input = InputMocker(["2", "201"])
    app.go_online_offline()

    print("\n===== ALL FEATURES EXECUTED SUCCESSFULLY =====\n")


if __name__ == "__main__":
    run_all_features()
