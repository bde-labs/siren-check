import os
import sys


def parity(digits):
    total = 0
    for index, char in enumerate(digits, start=1):
        digit = ord(char) - 48
        if index % 2:
            product = digit * 2
            total += product // 10 + product % 10
        else:
            total += digit
    return total


def main():
    if len(sys.argv) != 2 or (sys.argv[1].startswith('-') and sys.argv[1] != '-'):
        sys.stderr.write('usage: siren-check <file>\n')
        return 2
    try:
        if sys.argv[1] == '-':
            data = os.read(0, 65)
        else:
            fd = os.open(sys.argv[1], os.O_RDONLY)
            try:
                if os.path.isdir(sys.argv[1]):
                    raise OSError('directory')
                data = os.read(fd, 65)
            finally:
                os.close(fd)
    except OSError:
        sys.stdout.write('error unreadable\n')
        return 1
    if len(data) == 65:
        error = 'too-large'
    else:
        if data.endswith(b'\n'):
            data = data[:-1]
        if any(byte < 48 or byte > 57 for byte in data):
            error = 'bad-char'
        elif len(data) not in (9, 14):
            error = 'bad-length'
        elif parity(data.decode('ascii')) % 10:
            error = 'bad-check'
        else:
            sys.stdout.write('siren-check ' + data.decode('ascii') + '\n')
            return 0
    sys.stdout.write('error ' + error + '\n')
    return 1


if __name__ == '__main__':
    sys.exit(main())
