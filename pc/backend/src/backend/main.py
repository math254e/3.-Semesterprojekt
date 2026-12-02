#from application.route_planner import RoutePlanner
#from .protocol.encoder import ProtocolEncoder
#from .audio.dtmf_generator import DTMFGenerator
from .vision.vision import Vision

obstacle_coordinates = [
    (0, 0),
    (1, 2),
    (2, 3),
    (3, 1),
    (4, 5),
    (5, 6),
]

def main():
    # Initialize layers
    #application = RoutePlanner()
    #encoder = ProtocolEncoder()
    #audio = DTMFGenerator()
    vision = Vision()

    # Generate route
    #route = application.plan_route()
    route = [(100, 200), (300, 400), (500, 600), (700, 800), (900, 999)]

    # Encode commands into protocol packets
    #packets = encoder.encode(route)

    # Generate and transmit DTMF audio
    #audio.transmit(packets)

    vision.find_obsticals(True)


if __name__ == "__main__":
    main()