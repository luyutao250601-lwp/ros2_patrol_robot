import rclpy
from rclpy.node import Node
from autopatrol_interfaces.srv import SpeechText
import espeakng


class Speaker(Node):
    def __init__(self, node_name):
        super().__init__(node_name)
        self.speech_service_ = self.create_service(
            SpeechText, 'speech_text', self.speech_text_callback
        )
        self.speaker_ = espeakng.Speaker()
        self.speaker_.voice = 'cmn-latn-pinyin'
        
    
    def speech_text_callback(self, request, response):
        self.get_logger().info(f'正在朗读 %s' % request.text)
        self.speaker_.say(request.text)
        self.speaker_.wait()
        response.result = True
        return response
    

def main(args=None):
    rclpy.init(args=args)
    speaker = Speaker('speaker')
    rclpy.spin(speaker)
    # speaker.destroy_node()
    rclpy.shutdown()
