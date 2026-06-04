# IoTb / 物联板 Block Catalog

Source: local GeWu `codeful-desktop/resources/app.asar`

This focused catalog keeps only the hardware actually used by the Mars rover: `IoTb` / `物联板`.

## 物联板

- id: `IoTb`
- class: `IoTbBlock`
- blocks: `122`

| Category | Opcode | Text | Type | Python |
|---|---|---|---|---|
|  | `IoTb_printText` | 打印输出 [TEXT] | COMMAND | yes |
| 数字/模拟 | `IoTb_setDigitalOutput` | 设置 [DIGITAL_OUTPUT_PIN] 数字输出 [LEVEL] | COMMAND | yes |
| 数字/模拟 | `IoTb_loadDigitalOutput` | 读取 [DIGITAL_INPUT_PIN] 数字量 | REPORTER | yes |
| 数字/模拟 | `IoTb_setAnalogOutput` | 设置 [ANALOG_OUTPUT_PIN] 的模拟输出 [NUM] | COMMAND | yes |
| 数字/模拟 | `IoTb_loadAnalogOutput` | 读取管脚 [ANALOG_INPUT_PIN] 的模拟量 | REPORTER | yes |
| I2C | `IoTb_initI2C` | I2C初始化[I2C]sda[SDA]scl[SCL]频率[FREQUENCY] | COMMAND | yes |
| I2C | `IoTb_I2CWriteNumbers` | I2C[I2C]写入数字地址[ADRESS]值[VALUE] | COMMAND | yes |
| I2C | `IoTb_I2CLoadNumbers` | I2C[I2C]读取数字地址[ADRESS]字节[VALUE] | REPORTER | yes |
| I2C | `IoTb_I2CSearchDevices` | I2C[I2C]搜素I2C总线上的设备 | REPORTER | yes |
| I2C | `IoTb_I2CLoad` | I2C[I2C]读取 | REPORTER | yes |
| I2C | `IoTb_I2CLoadSuccess` | I2C[I2C]读取成功 | BOOLEAN | yes |
| OLED屏幕 | `IoTb_initOLED` | 初始化OLED屏幕 | COMMAND | yes |
| OLED屏幕 | `IoTb_setScreenShowType` | OLED显示[SHOW_TYPE] | COMMAND | yes |
| OLED屏幕 | `IoTb_setScreenDrawDot` | OLED 描点  X:[COORDINATE_X] Y:[COORDINATE_Y]为[LUMINANCE] | COMMAND | yes |
| OLED屏幕 | `IoTb_setScreenDrawLine` | OLED[ACTION]直线从点 X1:[COORDINATE_X1] Y1:[COORDINATE_Y1] 到点X2:[COORDINATE_X2] Y2:[COORDINATE_Y2] | COMMAND | yes |
| OLED屏幕 | `IoTb_setScreenDrawDirectionLine` | OLED [ACTION] [DIRECTION] 直线 点 X:[COORDINATE_X] Y:[COORDINATE_Y] 长度:[LENGTH] | COMMAND | yes |
| OLED屏幕 | `IoTb_setScreenDrawRectangle` | OLED[ACTION][TYPE]矩形 点X:[COORDINATE_X] Y:[COORDINATE_Y] 宽:[WIDTH] 高:[HEIGHT] | COMMAND | yes |
| OLED屏幕 | `IoTb_setScreenDrawCircular` | OLED[ACTION][TYPE]圆形 点X:[COORDINATE_X] Y:[COORDINATE_Y] 半径:[RADIUD] | COMMAND | yes |
| OLED屏幕 | `IoTb_setScreenDrawTriangle` | OLED[ACTION][TYPE]三角形 点1X1:[COORDINATE_X1] Y1:[COORDINATE_Y1] 点2X2:[COORDINATE_X2] Y2:[COORDINATE_Y2] 点3X3:[COORDINATE_X3] Y3:[COORDINATE_Y3] | COMMAND | yes |
| OLED屏幕 | `IoTb_setOLEDShowText` | OLED：字符串  X:[COORDINATE_X]  Y:[COORDINATE_Y] 字符串:[TEXT] | COMMAND | yes |
| OLED屏幕 | `IoTb_setOLEDShowRows` | OLED 第[ROW]行显示 [TEXT] | COMMAND | yes |
| OLED屏幕 | `IoTb_setOLEDClearRows` | OLED 清除第[ROW]行 | COMMAND | yes |
| OLED屏幕 | `IoTb_setOLEDScreenShow` | OLED：显示到屏幕 | COMMAND | yes |
| OLED屏幕 | `IoTb_clearOLED` | OLED：清空屏幕 | COMMAND | yes |
| OLED屏幕 | `IoTb_createOLEDModel` | 创建OLED模型: [VARIABLE] 宽:[WIDTH] 高:[HEIGHT] 模型:[MODEL] | COMMAND | yes |
| OLED屏幕 | `IoTb_loadOLEDModel` | OLED加载模型: [VARIABLE] 位置: X:[COORDINATE_X] Y:[COORDINATE_Y] | COMMAND | yes |
| PWM | `IoTb_initPWMAnalogOutput` | 初始化管脚[PWM_PIN]PWM模拟输出 | COMMAND | yes |
| PWM | `IoTb_setPWMAnalogOutputData` | 设置管脚[PWM_PIN]PWM模拟输出数值[NUM] | COMMAND | yes |
| PWM | `IoTb_setPWMAnalogOutputFrequency` | 设置管脚[PWM_PIN]PWM模拟输出频率[FREQUENCY] | COMMAND | yes |
| 执行器 | `IoTb_setServoAngle` | 设置舵机管脚 [DIGITAL_OUTPUT_PIN] 角度(0~180) [ANGLE] | COMMAND | yes |
| 执行器 | `IoTb_setLEDLight` | 设置LED灯 管脚[DIGITAL_OUTPUT_PIN] [SWITCH] | COMMAND | yes |
| 执行器 | `IoTb_setBuzzer` | 播放管脚[DIGITAL_OUTPUT_PIN]蜂鸣器的频率为[FREQ]值 时间为[TIME]秒 | COMMAND | yes |
| 执行器 | `IoTb_setFanMoudle` | 设置管脚[PWM_ANALOG_PIN]风扇频率[FREQ]转速[DUTY] | COMMAND | yes |
| 执行器 | `IoTb_setRelayLevel` | 设置管脚[DIGITAL_OUTPUT_PIN]继电器[SWITCH] | COMMAND | yes |
| 执行器 | `IoTb_setMotorSpeed` | 设置电机[MOTOR] 转向[DIRECTION] 速度[SPEED] | COMMAND | yes |
| 执行器 | `IoTb_displaySymbol` | 设置管脚SCL[SCL_PIN] SDA[SDA_PIN] 8*8点阵显示 [MATRIX] | COMMAND | yes |
| 传感器 | `IoTb_readInfraredTempValue` | 读取管脚SCL[SCL_PIN] SDA[SDA_PIN]红外测温的值 | REPORTER | yes |
| 传感器 | `IoTb_readInfraredTempValue1` | 读取管脚SCL[SCL_PIN] SDA[SDA_PIN]v30417红外测温的值 | REPORTER | yes |
| 传感器 | `IoTb_readHeartRateValue` | 读取管脚SCL[SCL_PIN] SDA[SDA_PIN]心率的值 | REPORTER | yes |
| 传感器 | `IoTb_readGestureValue` | 读取管脚SCL[SCL_PIN] SDA[SDA_PIN]手势识别的值 | REPORTER | yes |
| 传感器 | `IoTb_readSPLSensorValue` | 读取管脚SCL[SCL_PIN] SDA[SDA_PIN] [SPL_TYPE]传感器的值 | REPORTER | yes |
| 传感器 | `IoTb_ADCgetLM35temp` | LM35温度传感器 管脚：[DIGITAL_OUTPUT_PIN]获取温度 | REPORTER | yes |
| 传感器 | `IoTb_loadTemperatureHumiditySensorValue` | 读取管脚[DIGITAL_OUTPUT_PIN]温湿度传感器的[DHT]值 | REPORTER | yes |
| 传感器 | `IoTb_loadInfraredSensorValue` | 读取管脚[DIGITAL_INPUT_PIN]红外传感器的值 | REPORTER | yes |
| 传感器 | `IoTb_loadSoundSensorValue` | 读取管脚[ANALOG_INPUT_PIN]声音传感器的值 | REPORTER | yes |
| 传感器 | `IoTb_loadLightSensorValue` | 读取管脚[ANALOG_INPUT_PIN]光线传感器的值 | REPORTER | yes |
| 传感器 | `IoTb_loadVibrationSensor` | 读取管脚[DIGITAL_INPUT_PIN]震动传感器的值 | REPORTER | yes |
| 传感器 | `IoTb_loadSoilMoistureSensorValue` | 读取管脚[ANALOG_INPUT_PIN]土壤湿度传感器的值 | REPORTER | yes |
| 传感器 | `IoTb_loadUltrasonicSensor` | 读取超声波测距(cm) Trig管脚[DIGITAL_OUTPUT_PIN] Echo管脚[DIGITAL_INPUT_PIN]的值 | REPORTER | yes |
| 传感器 | `IoTb_initThreeAxis` | 三轴传感器MSA301[VARIABLE]初始化 SDA [SDA] SCL [SCL] | COMMAND | yes |
| 传感器 | `IoTb_loadThreeAxisValue` | 读取三轴传感器MSA301[VARIABLE] [THREEAXIS]值 | REPORTER | yes |
| 传感器 | `IoTb_initThreeAxisMSA311` | 三轴传感器MSA311[VARIABLE]初始化 SDA [SDA] SCL [SCL] | COMMAND | yes |
| 传感器 | `IoTb_loadThreeAxisValueMSA311` | 读取三轴传感器MSA311[VARIABLE] [THREEAXIS]值 | REPORTER | yes |
| 传感器 | `IoTb_readColorValue1` | 读取 SDA [SDA] SCL [SCL]颜色识别的值 | NOREPORTER | yes |
| 传感器 | `IoTb_readRFID` | 当读卡区SCK[CLOCK]SDA[SLAVE_SELECT]MISO[MISO]MOSI[MOSI]MFRC522_RST[MFRC522_RST]读取到RFID卡时 | CONDITIONAL | yes |
| 传感器 | `IoTb_getRFIDCardId` | 读取到的RFID卡号 | NOREPORTER | yes |
| 定位模块 | `IoTb_initGPS` | 初始化定位模块RX[RX]TX[TX] | COMMAND | yes |
| 定位模块 | `IoTb_GPSreadData` | 当定位模块获取到数据 | CONDITIONAL | yes |
| 定位模块 | `IoTb_GPSAnalysisData` | 当定位模块解析数据成功 | CONDITIONAL | yes |
| 定位模块 | `IoTb_GPSGetData` | 定位模块获取数据[VARIABLE] | REPORTER | yes |
| RGB | `IoTb_neopixelInitRGBlight` | RGB初始化 [RGB] 管脚 [RGB_PIN] 灯数 [NUM] | COMMAND | yes |
| RGB | `IoTb_neopixelsetRGBlight` | RGB灯 [RGB] 灯号 [NUM] 颜色[COLOR] | COMMAND | yes |
| RGB | `IoTb_rgbColor` | 红[RED]绿[GREEN]蓝[BLUE] | NOREPORTER | yes |
| RGB | `IoTb_neopixelTakeRGBlight` | RGB [RGB] 灯生效 | COMMAND | yes |
| MP3 | `IoTb_initMP3` | 初始化MP3通信RX[RX]TX[TX] | COMMAND | yes |
| MP3 | `IoTb_MP3MusicOperate` | MP3 [MP3_OPERATE] | COMMAND | yes |
| MP3 | `IoTb_MP3PlayNum` | MP3 播放曲目 [NUM] | COMMAND | yes |
| 数码管 | `IoTb_setDigitalTubeState` | 初始化四位数码管 SDA管脚[SDA] SCL管脚[SCL] 状态[DIGITAL_TUBE] | COMMAND | yes |
| 数码管 | `IoTb_setDigitalTubeShowNum` | 四位数码管显示数字[NUM] | COMMAND | yes |
| 数码管 | `IoTb_setDigitalTubeShowDot` | 四位数码管第[NUM]个小数点[SWITCH] | COMMAND | yes |
| 语音控制 | `IoTb_initUart` | 初始化串口：RX[RX_Pin] TX[TX_Pin]波特率:[BAUDRATE] | COMMAND | yes |
| 语音控制 | `IoTb_whileUartAny` | 当串口读到数据时 | BOOLEAN | yes |
| 语音控制 | `IoTb_uartReadline` | 串口读取当前一行数据赋值给[VARIABLE] | COMMAND | yes |
| 语音控制 | `IoTb_uartReadAll` | 串口读取所有数据赋值给[VARIABLE] | COMMAND | yes |
| 语音控制 | `IoTb_speechRecognition` | 当串口指令[CMD]为[Speech_Recognition]时 | CONDITIONAL | yes |
| 语音控制 | `IoTb_newSpeechRecognition` | (新)当串口指令[CMD]为[Speech_Recognition]时 | CONDITIONAL | yes |
| 语音控制 | `IoTb_uartWrite` | 串口写入数据[BYTES] | COMMAND | yes |
| modbus | `IoTb_parsingMessages` | 将串口数据[VARIABLE]解析出地址[ADDRESS]和数据[DATA] | COMMAND | yes |
| modbus | `IoTb_parsingAllMessages` | 解析串口数据[DATA](设备地址，寄存器地址，数据长度，数据) | REPORTER | yes |
| modbus | `IoTb_readSensor` | 读取传感器 设备地址：[DEV_ADDRESS] 寄存器地址：[REGISTER] 数据长度：[LENGTH] | REPORTER | yes |
| MQTT | `IoTb_initMqttServer` | 初始化mqtt客户端 [WIFI_NAME] [WIFI_PASSWORD] [DEVICE_ID] [NAME] | CONDITIONAL | yes |
| MQTT | `IoTb_addMqttTheme` | 当mqtt接收到主题：[NAME] 消息：[MSG]方法名：[FUNCTION] | CONDITIONAL | yes |
| MQTT | `IoTb_MqttIsConnect` | mqtt是否连接？ | REPORTER | yes |
| MQTT | `IoTb_MqttSendMessage` | mqtt发送默认主题消息：name:[MSG_NAME] value:[MESSAGE] | COMMAND | yes |
| MQTT | `IoTb_MqttSendMessageStr` | mqtt发送消息：[MESSAGE] | COMMAND | yes |
| MQTT | `IoTb_MqttSendCustomMessage` | mqtt自定义发送主题和消息：主题 [MSG_NAME] 消息[MESSAGE] | COMMAND | yes |
| 无线广播 | `IoTb_openRadio` | 开启无线广播 频道[CHANNEL] | COMMAND | yes |
| 无线广播 | `IoTb_closeRadio` | 关闭无线广播 | COMMAND | yes |
| 无线广播 | `IoTb_sendRadioMessage` | 发送无线广播 消息[MESSAGE] | COMMAND | yes |
| 无线广播 | `IoTb_receiveRadioMessage` | 当接收到无线广播消息：[MESSAGE] | CONDITIONAL | yes |
| 无线广播 | `IoTb_receiveArbitrarilyRadioMessage` | 当接收到任意无线广播消息时 | CONDITIONAL | yes |
| 无线广播 | `IoTb_receiveRadioOtherMessage` | 收到的无线广播消息 | NOREPORTER | yes |
| WIFI | `IoTb_oneClickConnectToWifi` | 一键式连接wifi 名称[WIFI_NAME] 密码[WIFI_PASSWORD] | COMMAND | yes |
| WIFI | `IoTb_wlanInit` | 初始化网络接口模式为 [WLANIF] | COMMAND | yes |
| WIFI | `IoTb_wlanSetActive` | [ACTIVE] 网络接口  | COMMAND | yes |
| WIFI | `IoTb_wlanGetActive` | 获取网络接口激活状态 | BOOLEAN | yes |
| WIFI | `IoTb_wlanGetUsableWifi` | 扫描可用wifi 的 [WLANINFO] | REPORTER | yes |
| WIFI | `IoTb_wlanConnectWifi` | 连接wifi 名称 [WIFINAME] 密码 [WIFIPASSWORD] | COMMAND | yes |
| WIFI | `IoTb_wlanWifiGetActive` | 获取wifi连接状态 | BOOLEAN | yes |
| WIFI | `IoTb_wlanWifigetInfo` | 获取wifi 的 [WIFIINFO] | REPORTER | yes |
| WIFI | `IoTb_wlanWifigetConfigInfo` | 获取wifi 的 [WLANWIFICONFIG] | REPORTER | yes |
| WIFI | `IoTb_wlanDisconnectWifi` | 断开 wifi 连接 | COMMAND | yes |
| WIFI | `IoTb_wlanSetConfigt` | 设置接入点名称 [ESSID] wifi通道 [CHANNEL] | COMMAND | yes |
| TCP/UDP | `IoTb_socketCreat` | 创建套接字[SOCK] 类型为 [SOCKTYPE] | COMMAND | yes |
| TCP/UDP | `IoTb_socketBindAddress` | 将套接字 [SOCK] 绑定到地址 [ADDRESS] 端口 [PORT] | COMMAND | yes |
| TCP/UDP | `IoTb_socketConnectAddress` | 将套接字 [SOCK] 连接到地址 [ADDRESS] 端口 [PORT] | COMMAND | yes |
| TCP/UDP | `IoTb_socketListen` | [SOCK] 开始监听传入连接  最大队列数 [NUM] | COMMAND | yes |
| TCP/UDP | `IoTb_socketaccept` | [SOCK] 接受连接并返回套接字对象 | REPORTER | yes |
| TCP/UDP | `IoTb_socketTCPConnRecv` | TCP [CONN] 接受套接字的数据  字节数 [COUNT] | REPORTER | yes |
| TCP/UDP | `IoTb_socketTCPSend` | TCP [CONN] 发送 [DATA] | COMMAND | yes |
| TCP/UDP | `IoTb_socketUDPConnRecv` | UDP [CONN] 接受套接字的数据  字节数 [COUNT] | REPORTER | yes |
| TCP/UDP | `IoTb_socketTXPSend` | UDP [CONN] 发送 [DATA] 至 地址 [ADDRESS] 端口 [PORT] | COMMAND | yes |
| TCP/UDP | `IoTb_socketclose` | [CONN] 关闭连接 | COMMAND | yes |
| 红外控制 | `IoTb_initInfraredData` | 红外接收到数据[VARIABLE] 参数 data,addr | CONDITIONAL | yes |
| 红外控制 | `IoTb_initInfraredSend` | 初始化红外发送 管脚[PIN] | COMMAND | yes |
| 红外控制 | `IoTb_infraredSendBinData` | 红外发送二进制数据: [DATA] | COMMAND | yes |
| 红外控制 | `IoTb_getInfraredData` | 红外接收 管脚[PIN] 执行[FUNCTION] | COMMAND | yes |
| 时间 | `IoTb_initDS3231Time` | DS3231 [TIME]初始化管脚SCL[SCL_PIN] SDA[SDA_PIN] | COMMAND | yes |
| 时间 | `IoTb_setDS3231Time` | DS3231 [TIME]设置时间 时[HOUR] 分[MIN] 秒[SECOND] | COMMAND | yes |
| 时间 | `IoTb_setDS3231Date` | DS3231 [TIME]设置日期 年[YEAR] 月[MONTH] 日[DAY] | COMMAND | yes |
| 时间 | `IoTb_readDS3231Time` | DS3231 [TIME]读取时间 | REPORTER | yes |
| 时间 | `IoTb_readDS3231Date` | DS3231 [TIME]读取日期 | REPORTER | yes |


