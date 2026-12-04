from rgbmatrix import RGBMatrix, RGBMatrixOptions

def light_settings():
    options = RGBMatrixOptions()
    options.rows = 64
    options.cols = 64
    options.chain_length = 1
    options.parallel = 1
    options.pwm_bits = 11
    options.gpio_slowdown = 4
    options.pwm_lsb_nanoseconds = 80
    options.brightness = 100
    options.hardware_mapping = 'adafruit-hat'
    options.drop_privileges = False
    matrix = RGBMatrix(options=options)
    return matrix