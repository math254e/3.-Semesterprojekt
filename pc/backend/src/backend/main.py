from application.route_planner import RoutePlanner
from protocol.encoder import ProtocolEncoder
from audio.dtmf_generator import DTMFGenerator


def main():
    # Initialize layers
    application = RoutePlanner()
    encoder = ProtocolEncoder()
    audio = DTMFGenerator()

    # Generate route
    route = application.plan_route()

    # Encode commands into protocol symbols
    symbols = encoder.encode(route)

    # Generate and transmit DTMF audio
    audio.transmit(symbols)


if __name__ == "__main__":
    main()