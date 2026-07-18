def get_converter(format, converters):
    for converter in converters:
        if converter.supports(format):
            return converter
    
    raise ValueError(f"No converter found for Format: {format}")