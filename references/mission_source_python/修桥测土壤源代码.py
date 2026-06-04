import machine
import time
import sonar

def carD(speed):
  if speed < 0:
    pin16 = machine.Pin(16,machine.Pin.OUT)
    pin16.value(0)
    pwm17.duty((0 - speed))

  if speed > 0:
    pin16 = machine.Pin(16,machine.Pin.OUT)
    pin16.value(1)
    pwm17.duty((1024 - speed))

  if speed == 0:
    pin16 = machine.Pin(16,machine.Pin.OUT)
    pin16.value(0)
    pwm17.duty(0)




def carC(speed):
  if speed < 0:
    pin2 = machine.Pin(2,machine.Pin.OUT)
    pin2.value(0)
    pwm4.duty((0 - speed))

  if speed > 0:
    pin2 = machine.Pin(2,machine.Pin.OUT)
    pin2.value(1)
    pwm4.duty((1024 - speed))

  if speed == 0:
    pin2 = machine.Pin(2,machine.Pin.OUT)
    pin2.value(0)
    pwm4.duty(0)




def carB(speed):
  if speed < 0:
    pin19 = machine.Pin(19,machine.Pin.OUT)
    pin19.value(0)
    pwm18.duty((0 - speed))

  if speed > 0:
    pin19 = machine.Pin(19,machine.Pin.OUT)
    pin19.value(1)
    pwm18.duty((1024 - speed))

  if speed == 0:
    pin19 = machine.Pin(19,machine.Pin.OUT)
    pin19.value(0)
    pwm18.duty(0)




def carA(speed):
  if speed < 0:
    pin12 = machine.Pin(12,machine.Pin.OUT)
    pin12.value(0)
    pwm21.duty((0 - speed))

  if speed > 0:
    pin12 = machine.Pin(12,machine.Pin.OUT)
    pin12.value(1)
    pwm21.duty((1024 - speed))

  if speed == 0:
    pin12 = machine.Pin(12,machine.Pin.OUT)
    pin12.value(0)
    pwm21.duty(0)




def servo(index,angle):
  ceshijiaodu = (20 + ((11 / 18) * angle))
  if index == 0:
    pwm5.duty(int(ceshijiaodu))

  if index == 1:
    pwm22.duty(int(ceshijiaodu))

  if index == 2:
    pwm23.duty(int(ceshijiaodu))




def set_servo(index,ration,speed):
  sensp[index][1] = ration
  sensp[index][2] = speed



def execute():
  global task
  # 后台更新舵机角度
  servo_start(1)
  # 如果是结束任务，就重新开始任务。否则就进行执行任务
  if task[task[0][0]][0] == "end":
    print('任务程序执行完成')
    # 小车停止，
    car_motor(0,0)
    time.sleep(5)
    # 设置任务重新开始，
    task[0][0] = 1
    print('重新开始任务：')
    print(task)
  else:
    # 每次执行程序，约使用5毫秒。避免程序执行太快。
    time.sleep(0.005)
    # 执行任务系统
    exe_renwu()




def analogRead(p):
  adc = machine.ADC(machine.Pin(p))
  adc.atten(machine.ADC.ATTN_11DB)
  return adc.read()

def get_red():
  global car_ss
  global S1
  global S2
  global S3
  global S4
  ss1 = analogRead(34)
  ss2 = analogRead(35)
  ss3 = analogRead(32)
  ss4 = analogRead(33)
  if ss1 > car_ss[0]:
    S1 = 1
  else:
    S1 = 0

  if ss2 > car_ss[1]:
    S2 = 1
  else:
    S2 = 0

  if ss3 > car_ss[2]:
    S3 = 1
  else:
    S3 = 0

  if ss4 > car_ss[3]:
    S4 = 1
  else:
    S4 = 0




def car_motor(sl,sr):
  sll = sl
  srr = sr
  if sll < -1023:
    sll = -1023

  if sll > 1023:
    sll = 1023

  if sll < 0:
    # 后转速度减小运行
    sll = (sll * 0.6)

  if srr < -1023:
    srr = -1023

  if srr > 1023:
    srr = 1023

  if srr < 0:
    # 后转速度减小运行
    srr = (srr * 0.6)

  # 前面俩轮速度增加一点，匹配小车稳定重心。
  slla = (sll * 1.05)
  sllb = (sll * 1)
  srrc = (srr * 1.05)
  srrd = (srr * 1)
  carA(int(slla))
  carB(int(sllb))
  carC(int(srrc))
  carD(int(srrd))



def servo_start(T):
  global sensp
  for count in range(T):
    for index in range(0,3,1):
      speed = sensp[index][2]
      if sensp[index][0] > sensp[index][1]:
        if (sensp[index][0] - sensp[index][1]) > speed:
          sensp[index][0] = (sensp[index][0] - speed)
        else:
          sensp[index][0] = sensp[index][1]


      if sensp[index][0] < sensp[index][1]:
        if (sensp[index][1] - sensp[index][0]) > speed:
          sensp[index][0] = (sensp[index][0] + speed)
        else:
          sensp[index][0] = sensp[index][1]


      servo(index,sensp[index][0] + bias[index])
    if T > 1:
      time.sleep(0.001)





def QianJin():
  global zhixing
  global sp
  global xunjispeed
  global task
  car_motor((zhixing * sp) + xunjispeed,(tiaozheng * sp) + xunjispeed)
  # 完成任务后，任务状态值增加1，
  task[0][0] = (task[0][0] + 1)
  time.sleep(1)



def HouTui():
  global zhixing
  global sp
  global xunjispeed
  global task
  car_motor(0 - ((zhixing * sp) + xunjispeed),0 - ((tiaozheng * sp) + xunjispeed))
  # 完成任务后，任务状态值增加1，
  task[0][0] = (task[0][0] + 1)
  time.sleep(1)



def QianJinRenWu():
  global S2
  global S3
  global zhixing
  global sp
  global xunjispeed
  global task
  for i in range(0,800,1):
    if S2 == 1 and S3 == 1:
      car_motor((zhixing * sp) + xunjispeed,(zhixing * sp) + xunjispeed)

    if S2 == 0 and S3 == 0:
      car_motor((zhixing * sp) + xunjispeed,(zhixing * sp) + xunjispeed)

    if S2 == 1 and S3 == 0:
      car_motor((tiaozheng * sp) + xunjispeed,(zhixing * sp) + xunjispeed)

    if S2 == 0 and S3 == 1:
      car_motor((zhixing * sp) + xunjispeed,(tiaozheng * sp) + xunjispeed)

    time.sleep(0.001)
  # 完成任务后，任务状态值增加1，
  task[0][0] = (task[0][0] + 1)



def WuRenWu():
  global xunjistate
  xunjistate = 1
  time.sleep(0.001)



def JiaSu():
  global zhixing
  global sp_01
  global xunjispeed
  global S1
  global S2
  global S3
  global S4
  global xunjistate
  # 加速临时速度值
  sp_01 = 9
  # 次数可以控制小车加速跑的距离
  for count in range(600):
    get_red()
    if S2 == 1 and S3 == 1:
      car_motor((zhixing * sp_01) + xunjispeed,(zhixing * sp_01) + xunjispeed)

    if S2 == 0 and S3 == 0:
      car_motor((zhixing * sp_01) + xunjispeed,(zhixing * sp_01) + xunjispeed)

    if S2 == 1 and S3 == 0:
      car_motor((tiaozheng * sp_01) + xunjispeed,(zhixing * sp_01) + xunjispeed)

    if S2 == 0 and S3 == 1:
      car_motor((zhixing * sp_01) + xunjispeed,(tiaozheng * sp_01) + xunjispeed)

    time.sleep(0.001)

  xunjistate = 1



def exe_renwu():
  global S1
  global S2
  global S3
  global S4
  global isstop_00
  global rw
  global zhixing
  global sp
  global xunjispeed
  global xunjistate
  global task
  global renwu
  global state
  global task_t
  # 刷新红外数据信息
  get_red()
  # 如果是在白色路上，小车就停止。否则就运行小车
  if S1 == 0 and S2 == 0 and S3 == 0 and S4 == 0:
    isstop_00 += 1
    # 如果多次没有检测到线路，
    if isstop_00 > 200:
      isstop_00 = 0
      # 小车停止
      car_motor(0,0)

  else:
    isstop_00 += 1
    # 小车俩路红外寻迹功能。
    if rw == 1:
      if S2 == 1 and S3 == 1:
        car_motor((zhixing * sp) + xunjispeed,(zhixing * sp) + xunjispeed)

      if S2 == 0 and S3 == 0:
        car_motor((zhixing * sp) + xunjispeed,(zhixing * sp) + xunjispeed)

      if S2 == 1 and S3 == 0:
        car_motor((tiaozheng * sp) + xunjispeed,(zhixing * sp) + xunjispeed)

      if S2 == 0 and S3 == 1:
        car_motor((zhixing * sp) + xunjispeed,(tiaozheng * sp) + xunjispeed)


    # 完成任务标志
    # 如果寻迹次数很多了，说明上个任务完成
    #
    # 否则继续去完成任务
    if xunjistate == 1:
      task[0][1] = (task[0][1] + 1)
      # 如果进入，则进行了正常一段时间的寻迹了，那么就完成当前任务，准备执行下一个任务
      if task[0][1] > task_t:
        print('任务完成：')
        # 打印出当前任务值
        print(task[0][0])
        # 完成任务后，任务状态值增加1，
        task[0][0] = (task[0][0] + 1)
        # 关闭自动完成任务标志
        xunjistate = 0
        # 新任务计数器归为0
        task[0][1] = 0

    else:
      # 是否检测到十字路后标志，
      #
      # 为1时左边检测到
      #
      # 为4时右边检测到
      state = 0
      # 判断边上寻迹和边上点
      if S1 == 1 and S2 == 1:
        state = 1

      if S3 == 1 and S4 == 1:
        state = 4

      # 获取当前执行的是哪个任务
      renwu = task[task[0][0]][1]
      # 如果是 全局任务加速
      #
      # 加速模式，电机加速和寻迹前进，约耗时一秒，完成后，马上去执行下一个任务
      if renwu == "加速":
        print('加速')
        JiaSu()

      # 如果是 全局任务直接后转
      #
      # 小车向前走一段距离，再完成后转
      if renwu == "直接后转":
        print('直接后转')
        ZhiJieHouZhuan()

      # 如果当前执行的任务是第4个，且是修桥取货任务，那么就执行清理障碍物功能。
      if task[0][0] == 4:
        print('清理障碍物')
        QingLiZhangAiWu()

      # 如果检测到了十字路口
      if state == 1 or state == 4:
        if renwu == "无任务":
          print('无任务')
          WuRenWu()

        if renwu == "前进任务":
          print('前进任务')
          QianJinRenWu()

        if renwu == "后转":
          print('后转')
          HouZhuan()

        if renwu == "左转":
          print('左转')
          ZuoZhuan()

        if renwu == "右转":
          YouZhuan()

        if renwu == "前进":
          print('前进')
          QianJin()

        if renwu == "后退":
          print('后退')
          HouTui()

        if renwu == "修桥任务":
          print('修桥任务')
          XiuQiaoRenWu()

        if renwu == "测土壤任务":
          print('测土壤任务')
          CeTuRangRenWu()

        if renwu == "取货":
          print('取货')
          QuHuo()

        if renwu == "放下货物":
          print('放下货物')
          FangXiaHuoWu()







def ZuoZhuan():
  global rot_speed
  global S3
  global car_ss
  global cuokai
  global xunjistate
  global rot_wtime
  car_motor(rot_speed,rot_speed)
  time.sleep(rot_wtime)
  lls = 0
  car_motor(0 - rot_speed,rot_speed)
  for i in range(0,500,1):
    if analogRead(32) > car_ss[1]:
      lls = 1
    else:
      lls = 0

    if i > cuokai:
      if lls == 1:
        xunjistate = 1
        time.sleep(0.005)
        break


    time.sleep(0.005)



def YouZhuan():
  global rot_speed
  global S3
  global car_ss
  global cuokai
  global xunjistate
  global rot_wtime
  car_motor(rot_speed,rot_speed)
  time.sleep(rot_wtime)
  lls = 0
  car_motor(rot_speed,0 - rot_speed)
  for i in range(0,500,1):
    if analogRead(32) > car_ss[2]:
      lls = 1
    else:
      lls = 0

    if i > cuokai:
      if lls == 1:
        xunjistate = 1
        time.sleep(0.005)
        break


    time.sleep(0.005)



def HouZhuan():
  global rot_speed
  global S3
  global car_ss
  global cuokai
  global xunjistate
  lls = 0
  car_motor(rot_speed,0 - rot_speed)
  for i in range(0,1000,1):
    if analogRead(32) > car_ss[2]:
      lls = 1
    else:
      lls = 0

    if i > (cuokai * 5):
      if lls == 1:
        xunjistate = 1
        time.sleep(0.01)
        break


    time.sleep(0.005)



def ZhiJieHouZhuan():
  global rot_speed
  global S3
  global 任务
  global car_ss
  global cuokai
  global task
  # 小车前进一段
  car_motor(rot_speed,rot_speed)
  time.sleep(1)
  # 小车开始后转
  car_motor(rot_speed,0 - rot_speed)
  # 最高执行1000次，否则放弃执行，
  for i in range(0,1000,1):
    # 如果检测到了后面的线
    if analogRead(32) > car_ss[2]:
      lls = 1
    else:
      lls = 0

    # 再次判断检测的线是否是后面的线。
    #
    # 当i的值大于错开值时，说明检测的是要求的线，否则检测的是其他黑线的影响，
    if i > (cuokai * 7):
      # 如果检测到了后面的线，就跳出当前循环，
      if lls == 1:
        time.sleep(0.01)
        break


    time.sleep(0.005)
  # 任务状态值增加1
  task[0][0] = (task[0][0] + 1)



def FangXiaHuoWu():
  global rot_speed
  global S3
  global car_ss
  global xunjistate
  global cuokai
  # 小车停止
  car_motor(0,0)
  time.sleep(0.5)
  # 小车前进一段距离，准备放下货物
  car_motor(rot_speed,rot_speed)
  time.sleep(0.5)
  # 小车停止
  car_motor(0,0)
  # 放下爪子，准备卸货
  set_servo(0,55,0.2)
  set_servo(1,150,0.2)
  set_servo(2,70,0.2)
  servo_start(1000)
  # 打开爪子
  set_servo(0,160,0.2)
  servo_start(1000)
  # 机械臂抬起来
  set_servo(0,150,0.2)
  set_servo(1,60,0.2)
  set_servo(2,100,0.2)
  servo_start(1000)
  # 小车后退
  car_motor(0 - rot_speed,0 - rot_speed)
  time.sleep(0.5)
  # 小车后转
  lls = 0
  car_motor(rot_speed,0 - rot_speed)
  for i in range(0,5000,1):
    if analogRead(32) > car_ss[2]:
      lls = 1
    else:
      lls = 0

    if i > (cuokai * 20):
      if lls == 1:
        xunjistate = 1
        time.sleep(0.01)
        break


    time.sleep(0.001)



def QuHuo():
  global rot_speed
  global S3
  global car_ss
  global xunjistate
  global cuokai
  # 小车停止
  car_motor(0,0)
  # 放下爪子，准备取货
  set_servo(0,160,0.2)
  set_servo(1,150,0.2)
  set_servo(2,70,0.2)
  servo_start(1000)
  time.sleep(0.5)
  # 小车前进一段距离，准备取货
  car_motor(rot_speed,rot_speed)
  time.sleep(1)
  # 小车停止
  car_motor(0,0)
  # 爪子抓起货物
  set_servo(0,55,0.2)
  set_servo(2,70,0.2)
  servo_start(1000)
  # 机械臂抬起来
  set_servo(0,55,0.2)
  set_servo(1,60,0.2)
  set_servo(2,100,0.2)
  servo_start(1000)
  # 小车后退
  car_motor(0 - rot_speed,0 - rot_speed)
  time.sleep(1.2)
  # 小车后转
  lls = 0
  car_motor(rot_speed,0 - rot_speed)
  for i in range(0,5000,1):
    if analogRead(32) > car_ss[2]:
      lls = 1
    else:
      lls = 0

    if i > (cuokai * 20):
      if lls == 1:
        xunjistate = 1
        time.sleep(0.01)
        break


    time.sleep(0.001)



def CeTuRangRenWu():
  global rot_speed
  global S3
  global car_ss
  global xunjistate
  global cuokai
  # 小车停止
  car_motor(0,0)
  set_servo(0,160,0.2)
  set_servo(1,60,0.2)
  set_servo(2,90,0.2)
  # 执行舵机角度到目标角度
  servo_start(1000)
  # 小车前进准备测土壤
  car_motor(rot_speed,rot_speed)
  time.sleep(1)
  car_motor(0,0)
  set_servo(1,120,0.2)
  set_servo(2,70,0.2)
  # 执行舵机角度到目标角度
  servo_start(600)
  # 检测土壤值
  for count in range(50):
    print(analogRead(36))
    time.sleep(0.1)

  # 机械臂抬起来
  set_servo(0,160,0.2)
  set_servo(1,60,0.2)
  set_servo(2,100,0.2)
  # 执行舵机角度到目标角度
  servo_start(1000)
  # 小车后退
  car_motor(0 - rot_speed,0 - rot_speed)
  time.sleep(0.7)
  # 小车后转
  lls = 0
  car_motor(rot_speed,0 - rot_speed)
  for i in range(0,5000,1):
    if analogRead(32) > car_ss[2]:
      lls = 1
    else:
      lls = 0

    if i > (cuokai * 20):
      if lls == 1:
        xunjistate = 1
        time.sleep(0.01)
        break


    time.sleep(0.001)



def XiuQiaoRenWu():
  global rot_speed
  global S3
  global car_ss
  global xunjistate
  global cuokai
  # 小车暂停
  car_motor(0,0)
  # 设置舵机角度
  set_servo(0,160,0.2)
  set_servo(1,130,0.2)
  set_servo(2,100,0.2)
  # 执行舵机到目标角度
  servo_start(1000)
  # 小车前进推桥
  car_motor(380,380)
  time.sleep(1.3)
  # 小车后退
  car_motor(0 - rot_speed,0 - rot_speed)
  time.sleep(1)
  # 后转功能
  lls = 0
  car_motor(rot_speed,0 - rot_speed)
  for i in range(0,5000,1):
    if analogRead(32) > car_ss[2]:
      lls = 1
    else:
      lls = 0

    if i > (cuokai * 20):
      if lls == 1:
        xunjistate = 1
        time.sleep(0.01)
        break


    time.sleep(0.001)
  # 设置舵机角度
  set_servo(0,160,0.1)
  set_servo(1,60,0.1)
  set_servo(2,100,0.1)



def QingLiZhangAiWu():
  chaoshengbo = sonar.Sonar(26, 27).checkdist()
  if chaoshengbo < 15:
    # 发送串口数据，播放前方有障碍物
    uart.write(b"\x7e\xff\x06\x03\x00\x00\x01\xef")
    # 小车停止
    car_motor(0,0)
    time.sleep(0.2)
    # 设置机械臂角度，用来推桥
    #
    # 设置舵机执行的目标角度，
    set_servo(0,90,0.2)
    set_servo(1,100,0.2)
    set_servo(2,90,0.2)
    # 执行舵机设置的目标角度
    servo_start(1000)
    # 小车往后拉桥
    car_motor(-450,-450)
    time.sleep(0.8)
    # 小车停止
    car_motor(0,0)
    # 机械臂抬起来
    set_servo(0,90,0.2)
    set_servo(1,100,0.2)
    set_servo(2,90,0.2)
    # 执行舵机设置的目标角度
    servo_start(1000)





uart = machine.UART(2, baudrate=9600 ,rx=22 ,tx=25, timeout=10)
# 初始化舵机pwm控制引脚
pwm5 = machine.PWM(machine.Pin(5))
# 设置舵机使用pwm的频率
pwm5.freq(50)
# 机械臂抬高引脚
pwm22 = machine.PWM(machine.Pin(22))
pwm22.freq(50)
# 机械臂前后引脚
pwm23 = machine.PWM(machine.Pin(23))
pwm23.freq(50)
# 初始化电机引脚，电机A
pin12 = machine.Pin(12,machine.Pin.OUT)
pin12.value(0)
pwm21 = machine.PWM(machine.Pin(21))
pwm21.duty(0)
# 初始化电机引脚，电机B
pin19 = machine.Pin(19,machine.Pin.OUT)
pin19.value(0)
pwm18 = machine.PWM(machine.Pin(18))
pwm18.duty(0)
# 初始化电机引脚，电机C
pin2 = machine.Pin(2,machine.Pin.OUT)
pin2.value(0)
pwm4 = machine.PWM(machine.Pin(4))
pwm4.duty(0)
# 初始化电机引脚，电机D
pin16 = machine.Pin(16,machine.Pin.OUT)
pin16.value(0)
pwm17 = machine.PWM(machine.Pin(17))
pwm17.duty(0)
# 初始化红外寻迹值变量
S1 = 0
S2 = 0
S3 = 0
S4 = 0
# 设置红外寻迹模拟数值判断的阈值
car_ss = [2000,2000,2000,2000]
# 系统变量。停止小车计数器
isstop_00 = 0
# 系统变量，寻迹辅助开关。为0时关闭寻迹辅助功能
rw = 1
# 系统变量，是否打开自动过任务
xunjistate = 0
# 系统变量。转弯时，默认错开当前路线的计数
cuokai = 60
# 初始化舵机存储表
sensp = []
# 添加三个舵机默认值
sensp.append([90,90,1])
sensp.append([90,90,1])
sensp.append([90,90,1])
# 设置舵机默认值
servo(0,90)
servo(1,90)
servo(2,90)

# 全局任务列表变量
task = [[1,0]]
# 设置舵机偏差值
bias = [0,0,0]
# 小车寻迹时，最低的寻迹速度，增加的总体数的。
xunjispeed = 1
# 小车速度倍数，小车默认行走的速度值。0-10
sp = 6.6
# 小车执行时的速度0-100
zhixing = 90
# 小车调整角度时，减速轮的速度值。0-100
tiaozheng = 60
# 正常任务完成后的计数次数。
task_t = 66
# 小车转弯时，向前走的延时。毫秒
rot_wtime = 0.5
# 小车转弯时，电机速度值。
rot_speed = 500
# 设置三个舵机默认的角度
servo(0,90)
servo(1,90)
servo(2,90)

# 设置任务列表
task.append([0,"无任务"])
task.append([0,"右转"])
task.append([0,"右转"])
task.append([0,"无任务"])
task.append([0,"左转"])
task.append([0,"左转"])
task.append([0,"修桥任务"])
task.append([0,"右转"])
task.append([0,"右转"])
task.append([0,"右转"])
task.append([0,"加速"])
task.append([0,"右转"])
task.append([0,"测土壤任务"])
task.append([0,"左转"])
task.append([0,"加速"])
task.append([0,"右转"])
task.append([0,"左转"])
task.append([0,"左转"])
task.append([0,"无任务"])
task.append([0,"直接后转"])
task.append(["end","end"])
time.sleep(5)
# 执行你得任务
while True:
  execute()
