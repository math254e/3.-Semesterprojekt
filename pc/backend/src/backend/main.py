from application.route_planner import RoutePlanner
from protocol.encoder import ProtocolEncoder
from audio.dtmf_generator import DTMFGenerator


def main():
    # Initialize layers
    application = RoutePlanner()
    protocol = ProtocolEncoder()
    audio = DTMFGenerator()

    # Generate route
    commands = application.plan_route()

    # Encode commands into protocol symbols
    symbols = protocol.encode(commands)

    # Generate and transmit DTMF audio
    audio.transmit(symbols)


if __name__ == "__main__":
    main()