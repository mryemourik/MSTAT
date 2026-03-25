from .controller import StatsController
from .view import MainWindow


def run() -> None:
    controller = StatsController()
    app = MainWindow(controller)
    app.mainloop()


if __name__ == "__main__":
    run()
