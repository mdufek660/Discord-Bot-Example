class CustomResponses:

    code = 0
    message = "dummy message"
    called_from = "dummy function"

    def __init__(self, code, message, called_from=None):
        self.code = code
        self.message = message
        self.called_from = called_from


