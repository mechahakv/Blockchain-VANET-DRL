
class RSU:

    def __init__(
        self,
        rsu_id,
        x,
        y,
        #communication_range=300
    ):
        self.rsu_id = rsu_id

        # Fixed position
        self.x = x
        self.y = y

        # Communication range
       # self.communication_range = communication_range

        # Connected entities
        self.neighbours = []

        # Messages received by the RSU
        self.message_history = []
