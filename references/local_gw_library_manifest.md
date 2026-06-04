# Local GW Library Manifest

This index was generated from local `.gw` files. It stores paths and compact structural summaries, not copies of the original projects.

- projects: `64`
- valid structurally: `64`

## Common Opcodes Across Library

- `IoTb_setMotorSpeed`: 203
- `IoTb_menu_MOTOR_MENU`: 203
- `IoTb_menu_DIRECTION_MENU`: 203
- `operator_equals`: 89
- `data_setvariableto`: 84
- `IoTb_menu_DIGITAL_INPUT_PIN_MENU`: 81
- `IoTb_menu_DIGITAL_OUTPUT_PIN_MENU`: 76
- `control_wait`: 75
- `math_uint10_number`: 69
- `control_if`: 65
- `control_forever`: 54
- `IoTb_printText`: 47
- `IoTb_setLEDLight`: 42
- `IoTb_menu_SWITCH_MENU`: 42
- `operator_and`: 41
- `operator_join`: 23
- `IoTb_loadDigitalOutput`: 21
- `IoTb_menu_ANALOG_INPUT_PIN_MENU`: 17
- `data_variablepythonchange`: 16
- `pythonSerial_write`: 16
- `IoTb_loadAnalogOutput`: 13
- `advanced_list_index_value`: 13
- `operator_gt`: 12
- `IoTb_setDigitalTubeShowNum`: 10
- `data_python_type_menu`: 10
- `pythonSerial_pin_menu`: 10
- `IoTb_loadThreeAxisValue`: 9
- `IoTb_menu_THREEAXIS_MENU`: 9
- `operator_multiply`: 9
- `control_if_else`: 9

## Projects

### LED台灯.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\LED台灯\LED台灯.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 18`
- variables: `我的变量`
- self-made blocks: `(none)`

### LED.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\LED灯\LED.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 18`
- variables: `我的变量`
- self-made blocks: `(none)`

### RGB灯.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\RGB灯\RGB灯.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `(none)`
- self-made blocks: `(none)`

### TT马达.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\TT马达\TT马达.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `(none)`
- self-made blocks: `(none)`

### 三轴加速度1.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\三轴加速度\程序\三轴加速度1.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 23, 22`
- variables: `myvariable, x, y, z`
- self-made blocks: `(none)`

### 三轴加速度2.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\三轴加速度\程序\三轴加速度2.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 23, 22`
- variables: `myvariable, x, y, z`
- self-made blocks: `(none)`

### 三轴加速度3_计步器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\三轴加速度\程序\三轴加速度3_计步器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 2, 4`
- variables: `bushu, g2, myvariable, x, y, z`
- self-made blocks: `(none)`

### 交通灯.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\交通灯\交通灯.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 16, 2, 4`
- variables: `(none)`
- self-made blocks: `(none)`

### 人体红外.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\人体红外\人体红外.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 17; DO: 23, 2`
- variables: `myvariable`
- self-made blocks: `(none)`

### 光线暗就开灯.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\光敏\光线暗就开灯.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 32; DO: 2`
- variables: `data`
- self-made blocks: `(none)`
- comments: 上传完程序后，遥控器拔出底部塑料片，对准红外接收按下各个按键，右下角打印出各个按键的值，-1为分隔符无用。用完后将塑料片再插入遥控器底部或拔出电池。

### 打印环境光线的值.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\光敏\打印环境光线的值.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 32`
- variables: `data`
- self-made blocks: `(none)`
- comments: 上传完程序后，遥控器拔出底部塑料片，对准红外接收按下各个按键，右下角打印出各个按键的值，-1为分隔符无用。用完后将塑料片再插入遥控器底部或拔出电池。

### 危险气体报警.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\危险气体传感器\程序\危险气体报警.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 34; DO: 2`
- variables: `myvariable, wxqt, yanwu, yehuaqi`
- self-made blocks: `(none)`

### 获取危险气体的值.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\危险气体传感器\程序\获取危险气体的值.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 34`
- variables: `myvariable, wxqt, yanwu, yehuaqi`
- self-made blocks: `(none)`

### 四位数码管.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\四位数码管、温湿度传感器\四位数码管.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 21, 22; DO: 16`
- variables: `温度, 湿度`
- self-made blocks: `(none)`
- comments: 用1和2来区分温度和湿度的值

### 土壤湿度.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\土壤湿度传感器\土壤湿度.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 32; DO: 17`
- variables: `(none)`
- self-made blocks: `(none)`

### 声音传感器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\声音传感器\声音传感器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 33; DO: 17`
- variables: `(none)`
- self-made blocks: `(none)`

### OLED屏显示大气压的值.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\大气压、OLED屏\OLED屏显示大气压的值.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 4, 17`
- variables: `myvariable`
- self-made blocks: `(none)`

### 大气压演示.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\大气压、OLED屏\大气压演示.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 4, 17`
- variables: `myvariable`
- self-made blocks: `(none)`

### 心率血氧+led点阵.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\心率血氧、OLED屏、点阵屏\程序\心率血氧+led点阵.gw`
- valid: `True`
- extensions: `['IoTb', 'matrix']`
- pins: `DI: 22, 21, 18, 19; DO: 2`
- variables: `myvariable, 心率血氧`
- self-made blocks: `(none)`

### 手势识别与LED点阵.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\手势识别、点阵屏\程序\手势识别与LED点阵.gw`
- valid: `True`
- extensions: `['IoTb', 'matrix']`
- pins: `DI: 22, 21, 2, 4`
- variables: `guangzhao, myvariable, shoushi`
- self-made blocks: `(none)`

### 按键.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\按键\按键.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 27; DO: 16`
- variables: `(none)`
- self-made blocks: `(none)`

### 摇杆.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\摇杆\摇杆.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 32, 36`
- variables: `(none)`
- self-made blocks: `(none)`
- comments: 值根据文档内打印出来的值调整

### 旋钮控制蜂鸣器频率.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\旋钮\旋钮控制蜂鸣器频率.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 35; DO: 2`
- variables: `旋钮`
- self-made blocks: `(none)`

### 定时闹钟.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\时钟传感器\程序\定时闹钟.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 21, 22; DO: 25`
- variables: `ds, myvariable`
- self-made blocks: `(none)`

### 语音控灯+时间日期切换2.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\时钟传感器\程序\语音控灯+时间日期切换2.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 22, 21, 19; DO: 32, 33, 25`
- variables: `myvariable, 余数, 按钮, 数据`
- self-made blocks: `(none)`
- comments: 值根据文档内打印出来的值调整

### 火焰传感器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\火焰传感器\火焰传感器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 23; DO: 2`
- variables: `(none)`
- self-made blocks: `(none)`

### 红外寻迹.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\红外寻迹传感器（红外接近开关）\红外寻迹.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 23; DO: 17`
- variables: `(none)`
- self-made blocks: `(none)`

### 打印遥控器的值.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\红外接收\打印遥控器的值.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 2`
- variables: `data`
- self-made blocks: `(none)`
- comments: 上传完程序后，遥控器拔出底部塑料片，对准红外接收按下各个按键，右下角打印出各个按键的值，-1为分隔符无用。用完后将塑料片再插入遥控器底部或拔出电池。

### 遥控开关灯.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\红外接收\遥控开关灯.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 2; DO: 4`
- variables: `data`
- self-made blocks: `(none)`
- comments: 上传完程序后，遥控器拔出底部塑料片，对准红外接收按下各个按键，右下角打印出各个按键的值，-1为分隔符无用。用完后将塑料片再插入遥控器底部或拔出电池。

### 红外测温.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\红外测温\程序\红外测温.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 18, 19, 4, 2; DO: 16`
- variables: `wendu`
- self-made blocks: `(none)`

### 红外测温2.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\红外测温V30417版本\红外测温2.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 4, 2, 22, 21; DO: 16`
- variables: `wendu`
- self-made blocks: `(none)`

### 舵机.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\舵机\舵机.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 5`
- variables: `(none)`
- self-made blocks: `(none)`

### 蓝牙键盘指令.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\蓝牙\蓝牙键盘指令.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `myvariable`
- self-made blocks: `(none)`
- comments: 蓝牙键盘按下字符串，

### 语音控灯+时间日期切换2.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\语音控灯+时间日期切换2.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 22, 21, 19; DO: 32, 33, 25`
- variables: `myvariable, 余数, 按钮, 数据`
- self-made blocks: `(none)`
- comments: 值根据文档内打印出来的值调整

### 新版语音识别传感器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\语音识别传感器\新版语音识别传感器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 2`
- variables: `数据`
- self-made blocks: `(none)`
- comments: 值根据文档内打印出来的值调整

### 旧版语音识别传感器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\语音识别传感器\旧版语音识别传感器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DO: 2`
- variables: `数据`
- self-made blocks: `(none)`
- comments: 值根据文档内打印出来的值调整

### 打印超声波传感器的值.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\超声波传感器\打印超声波传感器的值.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 22; DO: 23`
- variables: `(none)`
- self-made blocks: `(none)`

### 超声波传感器控制蜂鸣器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\超声波传感器\超声波传感器控制蜂鸣器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 22; DO: 23, 2`
- variables: `(none)`
- self-made blocks: `(none)`

### 金属触摸.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\金属触摸\金属触摸.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 23; DO: 2`
- variables: `(none)`
- self-made blocks: `(none)`

### 雨滴传感器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\雨滴\程序\雨滴传感器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 33; DI: 2; DO: 4`
- variables: `g2, myvariable, x, y, z, 雨滴, 雨滴数字量`
- self-made blocks: `(none)`

### 震动传感器.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\震动传感器\程序\震动传感器.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 16`
- variables: `敲门次数, 震动传感`
- self-made blocks: `(none)`

### 霍尔传感器读值.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\霍尔传感器\程序\霍尔传感器读值.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `A: 33; DI: 2`
- variables: `myvariable, 霍尔数字, 霍尔模拟`
- self-made blocks: `(none)`

### 新格物编程音频播放.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\音频播放模块使用方法\新格物编程音频播放.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `播放and暂停, 播放指令`
- self-made blocks: `(none)`
- comments: 默认播放下一首

### 音频播放.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\音频播放模块使用方法\音频播放.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 2, 4`
- variables: `播放and暂停, 播放指令`
- self-made blocks: `(none)`
- comments: 默认播放下一首

### 风扇.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明\风扇\风扇.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `(none)`
- self-made blocks: `(none)`
- comments: 用1和2来区分温度和湿度的值

### 10红外遥控左转右转.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\10红外遥控左转右转.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 19`
- variables: `addr, cb, data, i, myvariable, 按键`
- self-made blocks: `(none)`

### 11红外遥控前进后退.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\11红外遥控前进后退.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 19`
- variables: `addr, cb, data, i, myvariable, 按键`
- self-made blocks: `(none)`

### 11红外遥控加速停止.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\11红外遥控加速停止.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 19`
- variables: `addr, cb, data, i, myvariable, 按键`
- self-made blocks: `(none)`

### 12 红外循迹-前进停止.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\12 红外循迹-前进停止.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 34, 35, 32, 33`
- variables: `s1, s2, s3, s4, 我的变量`
- self-made blocks: `(none)`

### 13 红外循迹-左右转.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\13 红外循迹-左右转.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 34, 35, 32, 33`
- variables: `s1, s2, s3, s4, 我的变量`
- self-made blocks: `(none)`

### 14 红外循迹.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\14 红外循迹.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 34, 35, 32, 33`
- variables: `s1, s2, s3, s4, 我的变量`
- self-made blocks: `(none)`

### 2 组装与直行.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\2 组装与直行.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `myvariable, 前方测距`
- self-made blocks: `(none)`

### 3 魔力转圈圈(1)--逆时针转大圈.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\3 魔力转圈圈(1)--逆时针转大圈.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `(none)`
- self-made blocks: `(none)`

### 3 魔力转圈圈(2)--顺时针转小圈.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\3 魔力转圈圈(2)--顺时针转小圈.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `(none)`
- self-made blocks: `(none)`

### 3 魔力转圈圈(3)--原地转圈.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\3 魔力转圈圈(3)--原地转圈.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `(none)`
- self-made blocks: `(none)`

### 4 写字绘画(1)--写 口 字.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\4 写字绘画(1)--写 口 字.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `myvariable, 前方测距`
- self-made blocks: `(none)`

### 4 写字绘画(2)--画波浪线.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\4 写字绘画(2)--画波浪线.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `(none)`
- variables: `(none)`
- self-made blocks: `(none)`

### 5 控制小车停止.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\5 控制小车停止.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 26; DO: 25`
- variables: `myvariable, 前方测距`
- self-made blocks: `(none)`

### 5 控制小车前行.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\5 控制小车前行.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 26; DO: 25`
- variables: `myvariable, 前方测距`
- self-made blocks: `(none)`

### 6 自动判断(1)--自动停车.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\6 自动判断(1)--自动停车.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 26; DO: 25`
- variables: `myvariable, 前方测距`
- self-made blocks: `(none)`

### 6 自动判断(2)--右转90度避障.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\6 自动判断(2)--右转90度避障.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 26; DO: 25`
- variables: `myvariable, 前方测距`
- self-made blocks: `(none)`

### 7 择优避障.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\7 择优避障.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 26, 27, 23; DO: 25, 5, 22`
- variables: `前方测距, 右方测距, 左方测距`
- self-made blocks: `右方检测, 左方检测`

### 8红外遥控编码.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\8红外遥控编码.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 19`
- variables: `addr, cb, data, i, myvariable, 按键`
- self-made blocks: `(none)`

### 9红外遥控前进后退.gw
- path: `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码\9红外遥控前进后退.gw`
- valid: `True`
- extensions: `['IoTb']`
- pins: `DI: 19`
- variables: `addr, cb, data, i, myvariable, 按键`
- self-made blocks: `(none)`
