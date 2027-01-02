#Libraries 
import logging #For Logging Ip Adresses
from logging.handlers import RotatingFileHandler
import paramiko #ssh 
import socket
import threading

#Constant Variables
logging_format = logging.Formatter('%(message)s')
SSH_BANNER = "SSH-2.0-MySSHServer_1.0"

host_key = paramiko.RSAKey(filename='server.key')

#Loggers and files
funnel_logger = logging.getLogger('FlyLogger') #Flies are connected devices and funnels them into logs
funnel_logger.setLevel(logging.INFO)
funnel_handler = RotatingFileHandler ('nets.log', maxBytes=3000, backupCount=5 ) #Where Logs are outputted to
funnel_handler.setFormatter(logging_format)
funnel_logger.addHandler(funnel_handler)

creds_logger = logging.getLogger('CredsLogger') #Logs the commands said flies run
creds_logger.setLevel(logging.INFO)
creds_handler = RotatingFileHandler ('cmd_nets.log', maxBytes=3000, backupCount=5 ) #Where Logs are outputted to
creds_handler.setFormatter(logging_format)
creds_logger.addHandler(creds_handler)

# Fake (emulated) shell
def fake_shell(channel, client_ip):
    channel.send(b'corporate-jumpbox2$ ')  # We making a jumpbox environment
    command = b""  # Turns user inputs into commands

    while True:
        char = channel.recv(1)
        if not char:  # Closes channel if no input
            channel.close()
            break

        if char in (b'\r', b'\n'):  # Basically runs commands
            cmd = command.strip()
            parts = command.strip().split()
            cmd = parts[0] if parts else b""
            args = parts[1:]
            if cmd == b'exit':
                channel.send(b'\n Goodbye!\r\n')
                channel.close()
                break
            elif cmd == b'pwd':
                response = b"\n" + b'\\usr\\local' + b'\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'whoami':
                response = b'\ncorpuser1\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'ls':
                response = b'\njumpbox1.conf\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'cat jumpbox1.conf':
                response = b'\nNever Gonna Give You Up!\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'id': #rest of these were generated with AI
                response = b'\nuid=1001(corpuser1) gid=1001(corpuser1) groups=1001(corpuser1)\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'hostname':
                response = b'\njumpbox1\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'uname':
                if args == [b'-a']:
                    response = b'\nLinux jumpbox1 5.15.0-91-generic #101-Ubuntu SMP x86_64 GNU/Linux\r\n'
                    creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
                else:
                    response = b'\nLinux\r\n'
                    creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'cat' and args == [b'/etc/passwd']:
                response = b'\nroot:x:0:0:root:/root:/bin/bash\ncorpuser1:x:1001:1001::/usr/local:/bin/sh\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'ps':
                response = b'\n  PID TTY          TIME CMD\n 1042 pts/0    00:00:00 sh\n 1088 pts/0    00:00:00 sshd\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'env':
                response = b'\nUSER=corpuser1\nHOME=/usr/local\nSHELL=/bin/sh\nPATH=/usr/local/bin:/usr/bin:/bin\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'df':
                response = b'\nFilesystem     1K-blocks     Used Available Use% Mounted on\n/dev/sda1       41152896  8421104  30634640  22% /\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'curl' or cmd == b'wget':
                response = b'\ncommand disabled in restricted shell\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            elif cmd == b'help':
                response = b'\npwd whoami id hostname uname ls cat ps env df exit\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')
            else:
                response = b'\nsh: ' + cmd + b': not found\r\n'
                creds_logger.info(f'Command {command.strip()}' + 'excecuted by' + f'{client_ip}')

            channel.send(response)
            channel.send(b'corporate-jumpbox2$ ')
            command = b""
            continue

        command += char
        channel.send(char)  # Echo keystrokes back to the client

# SSH server

class Server(paramiko.ServerInterface):
    def __init__(self, client_ip, input_username=None, input_password=None): #def values
        self.client_ip = client_ip
        self.event = threading.Event()
        self.input_username = input_username
        self.input_password = input_password

    def check_channel_request(self, kind: str, chanid: int): #if the channel opened was a session open connection
        if kind == 'session':
            return paramiko.OPEN_SUCCEEDED

    def get_allowed_auths(self, username):
        return "password"

    def check_auth_password(self, username, password):
        funnel_logger.info(f'Client {self.client_ip} attempted connection with' + f'username: {username}' + f'password: {password}') #Logs attempted usernames and passwords
        creds_logger.info(f'{self.client_ip}, {username}, {password}')
        if self.input_username is not None and self.input_password is not None:
            if username == self.input_username and password == self.input_password:
                return paramiko.AUTH_SUCCESSFUL
            else:
                return paramiko.AUTH_FAILED
        else:
            return paramiko.AUTH_SUCCESSFUL

    def check_channel_shell_request(self, channel):
        self.event.set()
        return True

    def check_channel_pty_request(self, channel, term, width, height, pixelwidth, pixelheight, modes):
        return True

    def check_channel_exec_request(self, channel,command):
        command = str(command)
        return True 

def client_handle(client, addr, username, password): #Allows clients to maintain a connection
    client_ip = addr[0]
    print(f"{client_ip} has connected to the server.")
    transport = None

    try:

        transport = paramiko.Transport(client) #handles the session starts the server manages it
        transport.local_version = SSH_BANNER
        server = Server(client_ip=client_ip, input_username=username, input_password=password)

        transport.add_server_key(host_key) #public private key pair for connections

        transport.start_server(server=server)

        channel = transport.accept(100) #handles channel creation
        if channel is None:
            print("No Channel was opened. ")
            return

        standard_banner = (b"Yokoso Sakasama no Sekai!\r\n\r\n")
        channel.send(standard_banner)
        fake_shell(channel, client_ip=client_ip)
        
    except Exception as error: #when any error is found
        print (error)
        print("!!! Error !!!")

    finally: #No matter what happened close the connection
        try:

            transport.close()
        except Exception as error:
            print(error)
            print ("!!! Error !!!")
        client.close()


# Provision SSH honeypot

def honeypot(address, port, username, password): #Opens public port

    socket1 = socket.socket(socket.AF_INET, socket.SOCK_STREAM) #iPV4 and stateful TCP
    socket1.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    socket1.bind((address, port))

    socket1.listen(100) #limit
    print(f"SSH server is listening on {port}.")

    while True:
        try:
            client, addr = socket1.accept()
            ssh_honeypot_thread = threading.Thread(target=client_handle, args=(client, addr, username, password))
            ssh_honeypot_thread.start()


        except Exception as error:
            print(error)

if __name__ == "__main__":
    honeypot('127.0.0.1', 2223, username=None, password=None)