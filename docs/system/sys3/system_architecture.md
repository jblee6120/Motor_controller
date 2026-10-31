# MCTRL-C1-RA — SYS.3 시스템 아키텍처

문서 ID: SYS3-ARCH-001 · 개정0.1 · 2026-10-31 · Draft
참조: moteus c1 HW r1.2 / HW·FW commit `8f747f4ac448d117c1390b77ca2d80c27e751a56`
GUI 현재 데이터: `alm/data/workspace.json` · 이 문서/HTML은 생성 시점의 아키텍처 초안 사본이다.

![c1 기반 시스템 구성](system_architecture.svg)

# SYS.3 참조 채택과 개발 방향

사용자 결정(2026-10-31): moteus c1 보드와 펌웨어를 복제해 우리 용도로 커스텀한다. 초기 정격·주기·프로토콜은 원본을 채택하고 첫 구동까지의 변경을 작게 유지한다. 이 결정은 기존 Charter에서 원본 수치를 단순 비교값으로만 취급하던 방향을 갱신한다.

참조 HW는 hw/c1/r1.2, 참조 HW·FW 공통 커밋은 8f747f4ac448d117c1390b77ca2d80c27e751a56이다. 기존 REF-MOTEUS-C1-HW-001(2026-10-17)의 고정 형상과 일치한다. 임시 조사용 최신 main이 아니라 이 커밋을 설계 입력으로 사용했다. FW 제작/실행 시험 완료 또는 upstream release 채택을 뜻하지 않는다.

초기 아키텍처 선택:
- STM32G474CEU6/170 MHz, DRV8323S, 원본 3상 MOSFET/2 mΩ 션트/전류 CSA를 보존한다.
- onboard AS5047P와 원본 MotorPosition·FOC·position-mode 제어를 사용한다.
- PWM 30000 Hz, 제어 30000 Hz(주기 약 33.33 µs)를 최초 형상으로 고정한다.
- CAN FD 중재 1 Mbps/데이터 5 Mbps/BRS와 moteus 프로토콜을 사용한다.
- 원본 main polling + timer ISR/PendSV 구조로 시작한다. 신규 RTOS나 Simulink 생성 제어기로 교체하는 작업은 최초 구동의 선행 작업으로 추가하지 않는다.
- 외부 전원/모터/부하/지그는 시스템 경계 밖이다. 보드에는 전력부·센싱·MCU·FW·통신·설정/진단이 포함된다.

원본에서 승계하는 제품 목표는 최소10 V/명목24 V/절대최대51 V, 비냉각5 A/냉각14 A, peak20 A, 전압/PWM 의존 전력 제한, 38×38×9 mm 계열이다. 이 값은 같은 조건의 목표이며 서로 다른 한계를 한 운전점에 동시에 적용하는 뜻은 아니다. 피크 지속시간, 측정오차, 제어 응답의 임의 수치는 새로 만들지 않았다.

커스텀의 기본 순서: 원본 호환 첫 구동 → 설정/형상 저장 → 필요한 커넥터·패드·기구 변경 → 해당 영향만 재검증. 모터에 대한 극수·R/L/Kv·자석 정렬과 gain 튜닝은 실제 조립체에서 수행한다.

상태: 아키텍처 Draft 0.1. SYS.2 46건의 기존 ID와 상태는 유지하며 SYS.3 할당 링크를 추가한다. SYS.2와 원본 사이의 차이는 SYS3-DOC-004에서 실제 구현/설정 작업으로 처리한다. 특성상 별도 검증이 필요한 차이가 있다고 해서 본 초안 작성을 중단하지 않는다.

출처: [R01 c1 회로·PCB](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/moteus_c1.kicad_pcb) · [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R15 제어 설정과 모드](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_structs.h#L497) · [R17 제어율·모드 전환·보호·정지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_control.h#L134) · [R23 제품 사양과 전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12) · [R25 위치·속도·토크 명령 의미](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/control-modes.md#L5) · [R30 저장소 라이선스](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/LICENSE)

## 시스템 요소와 책임

### SYS-ARC-001 — 전원 입력·DC 링크·로직 전원

c1 r1.2의 XT30/V+·GND 입력, TVS, DC 링크 세라믹 커패시터, MAX15062BATA+T의 5 V, TLV70233PDBVR의 3.3 V 레일을 기본으로 복제한다. 전원·접지·디커플링·전력 배선의 연결을 유지한다.
외부 DC 전원에서 전력부와 로직 전원으로 에너지를 공급한다. 초기 Bring-up은 명목 24 V 계열의 제한전류 전원에서 시작하는 실행 계획이다. 참조 보드의 최소 입력은 10 V, 절대최대는 51 V이며 51 V를 정상 시험점으로 자동 채택하지 않는다.
DC 버스 회생 에너지의 최종 흡수는 외부 전원/배터리/제동 구성의 책임이다. 원본은 역극성 보호를 제공하지 않는다. 자체 보드에 보호회로를 추가하면 입력 과도와 전압강하의 변경 영향을 분석한다.
하드웨어는 입력·전원 변환·DC 링크를, 펌웨어는 버스전압 관측과 출력 제한 요청을 담당한다. 전압·온도 관측은 SYS-ARC-003, 제한 정책은 SYS-ARC-008과 연결한다.

출처: [R01 c1 회로·PCB](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/moteus_c1.kicad_pcb) · [R02 전원 입력·5V·3.3V](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/power_input.kicad_sch) · [R23 제품 사양과 전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12) · [R26 전원·회생의 외부 책임](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82)

### SYS-ARC-002 — 3상 인버터·DRV8323 게이트 구동

DRV8323SRTAR와 TPN19008QM,LQ MOSFET 6개로 구성된 c1의 3개 하프브리지를 복제한다. MCU의 3개 PWM을 DRV8323의 3x PWM 모드로 입력한다.
MOTOR_ENABLE은 드라이버 초기화/설정 전원 상태를, MOTOR_HIZ는 출력 power 경로를 제어한다. nFAULT는 MCU로 입력되고 SPI는 설정과 고장 원인을 읽는 데 사용한다. 신호 이름만으로 극성을 추정하지 않고 R19의 PowerOn/PowerOff 동작과 회로를 함께 따른다.
원본 c1 설정은 CSA gain 20, dead time 50 ns, OCP latched fault, OCP deglitch 4 µs, VDS level 940 mV이다. 이는 IC 설정값이며 제품 20 A에 대응하는 정밀한 전류 트립 보증값이 아니다.
기판 배치·게이트 루프·MOSFET 대체·방열 변경은 원본 전류 성능에 직접 영향을 준다. 최초 동작에서는 원본 소자와 레이아웃을 최대한 보존하고 커넥터 및 관측점 커스텀을 별도 변경으로 식별한다.

출처: [R01 c1 회로·PCB](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/moteus_c1.kicad_pcb) · [R03 게이트 드라이버](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/gate_driver.kicad_sch) · [R04 3상 하프브리지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/h_bridge.kicad_sch) · [R18 DRV8323 설정 기본값](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.h#L224) · [R19 DRV8323 enable·SPI·출력](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.cc#L77)

### SYS-ARC-003 — 전류·버스전압·온도 센싱

3개 저측 2 mΩ 션트 → DRV8323 CSA → 22 Ω/1 nF 필터 → MCU ADC로 상전류를 취득한다. c1 기본 current_sense_ohm=0.002와 CSA gain=20을 함께 유지한다. ADC raw, offset, 전류 A 변환의 스케일을 하나의 조합으로 관리한다.
상전류 입력은 PA3/ADC1, PA6/ADC2, PB1/ADC3이다. 버스전압은 PA9/ADC5, FET 보드온도는 PB12/ADC4, 모터온도는 PA8/ADC5를 사용한다. ADC5의 버스전압·모터온도 채널은 제어 사이클마다 번갈아 취득한다.
ADC sampling은 원본 PWM 타이밍과 LPTIM1 trigger 및 CSA settling 시간에 연동한다. 30 kHz 제어에서 상전류와 FET 온도는 사이클 단위, ADC5의 각 채널은 코드상 약 15 ksample/s가 된다. 필터를 거친 보호 판단 대역폭과 동일한 뜻은 아니다.
활성화 전 256회 전류 offset 교정을 수행하며, 이는 모터의 전기각/저항/인덕턴스 캘리브레이션과 구분한다. 전류·전압·온도 측정 오차의 실물 보증값은 Bring-up 후 계측으로 정한다.

출처: [R03 게이트 드라이버](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/gate_driver.kicad_sch) · [R05 전류 입력 필터](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/current_sense.kicad_sch) · [R06 전압·온도 측정](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/vt_sense.kicad_sch) · [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433) · [R18 DRV8323 설정 기본값](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.h#L224)

### SYS-ARC-004 — AS5047P 회전자 피드백·위치 추정

온보드 AS5047P-ATSM과 축 중심에 설치한 직경방향 착자 자석 구성을 초기 표준 피드백으로 채택한다. 원본 AUX1 onboard SPI 경로와 14 bit(16384 count/rev) 설정을 유지한다. 센서 분해능을 시스템 절대 정확도로 간주하지 않는다.
센서 CS는 PB2, SPI CLK/MISO/MOSI는 PA5/PB4/PA7이다. AUX2의 외부 엔코더·UART·GPIO 기능은 원본 능력을 보존하되 첫 동작의 필수 경로로 추가하지 않는다.
MotorPosition은 센서값을 로터 전기각, 출력 위치·속도와 연결한다. 모터 극수, 방향, 기어비, 전기각 offset은 실제 모터/조립체에서 설정·캘리브레이션한다.
자석 중심·공극·보드 고정·배선은 시스템 인터페이스의 일부다. 센서 통신 실패·값 불연속·위치 epoch 변경과 고장 반응을 원본 로직 및 실물 시험으로 검토한다.

출처: [R09 온보드 엔코더](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux1.kicad_sch) · [R10 외부 센서 AUX2](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux2.kicad_sch) · [R20 CAN 레지스터와 AUX 연결](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_controller.cc#L370) · [R21 엔코더 취득·위치 처리](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/motor_position.h#L64) · [R22 온보드 엔코더 기본 모드](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/aux_port.h#L65)

### SYS-ARC-005 — STM32G474 플랫폼·HW 식별·실행 기반

STM32G474CEU6, 170 MHz, 원본 PWM/ADC/SPI/FDCAN 핀 및 클럭 구성을 채택한다. 초기 구현에서 RTOS 또는 별도 생성 제어 코드로 실행 구조를 교체하지 않는다. 원본 main polling과 인터럽트 구조로 첫 제품을 구동한다.
c1은 firmware family=2이다. PB10 pull-down과 PB11 floating으로 family가 검출되며, 보드 revision 검출 경로도 보존한다. family=2 선택은 핀맵·2 mΩ 센싱·20 A 설정·전력 곡선 선택에 영향을 준다.
기본 pwm_rate_hz=30000에서 제어 ISR도 30000 Hz(약 33.33 µs)이다. 30000 Hz를 넘는 PWM 설정에서는 interrupt_divisor=2로 제어가 PWM의 절반 주기로 실행된다. 최초 형상은 PWM과 제어 모두 30 kHz로 고정한다.
고우선순위 PWM timer ISR의 센싱 구간과 낮은 우선순위 PendSV의 제어 구간, 메인 루프의 통신 처리 및 약 1 ms polling을 유지한다. 완료 시간과 jitter는 해당 HW/FW 빌드에서 측정할 검증 항목이다.

출처: [R07 MCU·SWD](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/stm32g4.kicad_sch) · [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R13 공통 PWM 핀](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.h#L37) · [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433) · [R17 제어율·모드 전환·보호·정지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_control.h#L134)

### SYS-ARC-006 — 원본 FOC·위치/속도/토크 제어

원본 BldcServo의 3상 전류 처리, D/Q 변환, D/Q 전류 PI, 전압 제한과 3상 PWM 출력을 재사용한다. 외부 루프는 원본 position mode의 통합 위치/속도 PID와 feedforward torque로 구성한다. 별도의 신규 속도 PI를 추가한 3중 cascade로 재해석하지 않는다.
위치, 속도, 토크 제어는 원본 position-mode 명령과 kp/kd/ilimit scaling을 통해 사용한다. 속도 명령은 position=NaN, torque 중심 명령은 위치 이득 scaling을 0으로 두고 feedforward torque를 사용한다. 직접 D/Q 전류 모드(9)는 원본에 있지만 첫 호스트 운전의 표준 경로로 삼지 않는다.
운전 호스트는 원본 position-mode watchdog이 적용되는 경로를 우선 사용한다. raw current/PWM/voltage 모드는 시험·교정 용도로 제한하고, 제품 운전에 사용하려면 watchdog 적용 범위를 별도 확인한다.
전류·전력·온도·속도·위치 한계와 적분기 제한/모드 변경 시 reset을 원본대로 유지한다. 모터별 PI/PID와 기계 응답은 실제 모터 캘리브레이션·튜닝으로 정하며 특정 오차/정착시간을 복제만으로 충족 처리하지 않는다.

출처: [R15 제어 설정과 모드](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_structs.h#L497) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433) · [R17 제어율·모드 전환·보호·정지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_control.h#L134) · [R25 위치·속도·토크 명령 의미](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/control-modes.md#L5) · [R27 제어 구조 설명](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/theory.md)

### SYS-ARC-007 — CAN FD·호스트 명령·텔레메트리

TCAN1057AEVDRQ1과 c1 CAN 배선을 유지하고 원본 moteus 레지스터/진단 프로토콜을 채택한다. 기본 CAN 설정은 중재 1 Mbps, 데이터 5 Mbps, FD frame/BRS 활성이다. 기존 moteus_tool·tview·Python/C++ 클라이언트 활용을 초기 인터페이스 목표로 한다.
MCU TX/RX는 PB6/PB5이고 CAN1과 CAN_DBG1은 동일 버스다. c1 기본 설계에서 온보드 120 Ω 종단은 미실장이므로 외부 버스 양단 종단을 구성한다.
명령은 레지스터 mode·목표값·timeout을 통해 전달한다. 독립 Enable 메시지를 새로 추가하지 않고 명시적인 비정지 mode 명령으로 구동을 시작한다. stopped(0) 명령으로 중지한다.
호스트는 mode, position, velocity, torque/current, bus voltage, 온도, fault를 조회한다. CAN의 전송률과 제어 ISR 주기는 별개다. 주기적 호스트 갱신 기한은 watchdog보다 충분히 짧게 설정하고 실제 버스 부하에서 검증한다.

출처: [R08 CAN 물리층](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/can.kicad_sch) · [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R20 CAN 레지스터와 AUX 연결](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_controller.cc#L370) · [R24 명령 프로토콜](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/protocol/can.md#L19) · [R25 위치·속도·토크 명령 의미](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/control-modes.md#L5) · [R28 설정·타임아웃](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/configuration.md#L290)

### SYS-ARC-008 — 보호·Fault·출력 제한 조정

하드웨어의 DRV8323 UVLO/OCP/게이트 고장/열 보호와 펌웨어의 전압·온도·전류·전력·위치·명령 timeout 제한을 함께 사용한다. 하드웨어 고장 경로와 제어 사이클에서 수행되는 소프트웨어 판단을 구별한다.
원본 c1 전력 제한은 30 kHz에서 28 V 이하 250 W, 41 V 이상 150 W이며 중간은 선형 보간한다. 전압/PWM/온도/전류 한계를 동시에 적용하고 override_board_max_power는 false로 유지한다.
원본 default_timeout_s=0.1 s, timeout_mode=12(영속도 제어)이다. timeout mode(11)는 stopped 명령으로 해제한다. 이 동작을 PWM 즉시 차단으로 설명하지 않는다.
원본 stopped/fault 처리에는 cooldown이 포함된다. software stop의 gate 비활성 1 ms 요구와 일치한다고 가정하지 않는다. 참조 FW의 c1 max_voltage 기본 54 V와 제품 절대최대 51 V의 차이는 설정 점검 항목으로 남기고, 초기 동작은 24 V에서 수행한다. 자세한 적용 차이는 SYS3-DOC-004에 기록한다.

출처: [R15 제어 설정과 모드](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_structs.h#L497) · [R17 제어율·모드 전환·보호·정지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_control.h#L134) · [R18 DRV8323 설정 기본값](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.h#L224) · [R19 DRV8323 enable·SPI·출력](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.cc#L77) · [R23 제품 사양과 전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12) · [R26 전원·회생의 외부 책임](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82) · [R28 설정·타임아웃](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/configuration.md#L290)

### SYS-ARC-009 — 설정·캘리브레이션·SWD/CAN 업데이트

원본 PersistentConfig의 Flash load/save, moteus_tool의 모터 캘리브레이션, telemetry/diagnostic tunnel, SWD/CAN 업데이트 경로를 재사용한다. 신품 MCU에는 원본에 맞는 bootloader와 application 형상을 SWD로 준비하고 이후 CAN 업데이트를 활용한다.
모터 극수, 방향, 저항·인덕턴스, Kv, encoder/전기각 정렬과 제어 이득은 실제 모터 구성의 산출물로 저장한다. 모터 교체나 센싱 스케일 변경 시 기존 설정을 그대로 재사용하지 않는다.
HW Rev, upstream FW SHA, 자체 수정 SHA, 설정 덤프, 모터/자석/방열 구성을 하나의 Bring-up 형상으로 기록한다. 처음 정상 구동한 형상을 복원 가능하게 보관한다.
SWD 핀맵과 LED/DAC 관측점을 보존한다. 손상된 Flash와 유효하지 않은 파라미터에 대한 거부 동작은 원본 코드 존재만으로 SYS-REQ-031 통과 처리하지 않고 별도 시험한다.

출처: [R07 MCU·SWD](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/stm32g4.kicad_sch) · [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R20 CAN 레지스터와 AUX 연결](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_controller.cc#L370) · [R21 엔코더 취득·위치 처리](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/motor_position.h#L64) · [R28 설정·타임아웃](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/configuration.md#L290) · [R29 빌드·SWD·CAN 업데이트](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/firmware.md)

### SYS-ARC-010 — 기구·열·커넥터·제조 경계

c1 r1.2의 38×38 mm 보드, 4층/1.6 mm PCB, 자석 중심 배치와 전력 접속을 복제 시작점으로 사용한다. 자체 HW Rev.A와 원본 c1 r1.2를 서로 다른 제품 형상으로 식별한다.
비냉각 5 A/냉각 14 A, peak 20 A는 원본의 조건부 목표로 채택한다. 연속 상전류의 정의·온도·방열 조건과 peak 지속시간은 원본 자료에서 보증되지 않은 값을 임의로 만들지 않는다.
커넥터/테스트 패드/장착 방식을 커스텀하더라도 모터상·전원·CAN·센서/SWD의 전기적 의미와 MCU 연결을 먼저 유지한다. 전력 동박·층구성·MOSFET·게이트 구동·션트 변경은 동등 성능 확인이 필요한 변경이다.
현재 hw/foc_driver_dev에는 전원 입력/전원부 중심의 작업 파일이 있다. 본 아키텍처는 완성된 제조 설계 판정이 아니며 나머지 c1 블록 이식과 원본 대비 차이 확인이 다음 실행 작업이다.

출처: [R01 c1 회로·PCB](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/moteus_c1.kicad_pcb) · [R07 MCU·SWD](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/stm32g4.kicad_sch) · [R08 CAN 물리층](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/can.kicad_sch) · [R09 온보드 엔코더](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux1.kicad_sch) · [R10 외부 센서 AUX2](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux2.kicad_sch) · [R23 제품 사양과 전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12) · [R26 전원·회생의 외부 책임](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82)


# 동작·상태·실행 주기

![주요 모드 전이](mode_transitions.svg)

## 전원 인가와 구동 시작
1. 전원과 5 V/3.3 V가 안정된 뒤 STM32 clock, HW family/revision과 핀맵을 초기화한다.
2. PersistentConfig를 읽고 CAN 필터·ID·제어 설정을 적용한다. 최초 mode는 stopped(0)이다.
3. 호스트가 명시적인 non-stopped mode와 목표를 보내면 enabling(2)으로 진입한다. Enable-only 독자 메시지는 최초 형상에 추가하지 않는다.
4. DRV8323 enable/SPI 설정과 대기 절차 후 calibrating(3)에서 전류 offset 256개를 취득한다. calibration complete(4)를 거쳐 요청 mode로 진입한다.
5. 모터 전기각·극수·R/L 등은 사전에 moteus_tool 캘리브레이션으로 준비한 설정을 사용한다. 전류 offset 교정과 모터 캘리브레이션을 구분한다.

## 정상 제어 한 사이클
PWM timer 고우선순위 ISR → PWM 중심 부근 ADC sampling/LPTIM1 동기 → PendSV에서 ADC·encoder 취득 및 위치/전류 도출 → 명령 mode/limit/fault 판단 → 위치/속도 PID 및 D/Q 전류 PI → 전압 제한/3상 PWM 갱신 순서다. 명령 처리·상태 조회는 main polling에서 수행한다.

기본 PWM·제어는 각각 30 kHz, 한 제어 주기는 약33.33 µs이다. PWM을30 kHz 초과로 바꾸면 원본 RateConfig가 divisor2를 적용하므로 두 주파수가 달라진다. 이번 초안에서는30/30 kHz를 사용한다. ADC5의 버스전압/모터온도는 번갈아 샘플하므로 각 채널 약15 ksample/s이며, 필터 후 판단 응답과 구분한다. 메인 루프의 PollMillisecond는 약1 ms, DRV status polling은10 ms 코드 간격이다. 지터/WCET/응답시간은 실측 전이다.

## 명령 의미
position mode(10)는 통합 위치/속도 PID와 feedforward torque로 목표Iq를 만든다. 위치[rev], 속도[rev/s], 토크[Nm]의 원본 단위를 유지한다. 속도 제어는 position=NaN으로, torque 중심 제어는 위치 이득 scaling을0으로 사용하는 원본 방식으로 시작한다. raw current mode(9)는 D/Q 전류 직접 명령이며 기본 watchdog 적용 범위가 다르므로 시험용으로 제한한다.

## Stop·Fault·timeout
stopped(0) 요청 또는 software fault(1)는 원본 ISR_DoStopped 경로를 사용한다. 기본 cooldown_cycles=256, cooldown_brake=64에서 앞부분은 0전류 제어, 뒷부분은 HiZ, 이후 DoHardStop으로 드라이버를 disable한다. 30 kHz의256사이클은 코드상 약8.53 ms이며 실측 gate-off 시간이나 모터 정지시간을 의미하지 않는다. 따라서 기존 SYS-REQ-014의1 ms gate 비활성 요구는 원본 기본 stop과 같은 것으로 처리하지 않는다.

position/stay-within-bounds에서 command watchdog이 만료되면 mode11(position timeout)으로 잠긴다. 기본 default_timeout_s=0.1 s, timeout_mode=12는 영속도 감쇠 제어다. PWM 차단과 같지 않으며 mode0 명령이 복귀 경로다. 직접 current/PWM/voltage mode까지 같은 watchdog이 적용된다고 가정하지 않는다. 이번 제품의 최초 호스트 운전은 position-mode 기반 명령 경로를 사용한다.

DRV8323 OCP 등 하드웨어 보호는 IC 내부에서 동작한다. MCU의 nFAULT 검출 및 SPI 진단은 소프트웨어 상태 보고와 연결한다. software fault 출력 정책은 원본 cooldown을 포함하므로 Fault→즉시HiZ가 필요하면 명시적인 커스텀으로 구현/검증한다.

## 회생
감속 에너지는 DC 링크와 외부 전원으로 돌아갈 수 있다. 원본의 전력 제한·flux braking·선택적 regen limit 기능을 보존한다. 실제 부하 관성·전원 흡수 능력에 맞춘 설정은 Bring-up 형상의 일부이며 TVS/DC 링크만으로 지속 흡수를 보증하지 않는다.

출처: [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R15 제어 설정과 모드](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_structs.h#L497) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433) · [R17 제어율·모드 전환·보호·정지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_control.h#L134) · [R19 DRV8323 enable·SPI·출력](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.cc#L77) · [R25 위치·속도·토크 명령 의미](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/control-modes.md#L5) · [R26 전원·회생의 외부 책임](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82) · [R28 설정·타임아웃](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/configuration.md#L290)

# 인터페이스·HW/SW 계약

각 행은 실제 c1 r1.2 및 고정 FW에서 확인한 초기 계약이다. 커넥터를 바꾸더라도 신호 의미와 MCU 핀을 먼저 유지한다.

IF-01 · 외부 DC ↔ 전원/DC 링크
경로: V+, GND / XT30·보드 패드
계약: 전력은 양방향. 10 V 최소·24 V 명목·51 V 절대최대 참조. 회생 흡수와 과도 여유는 외부 전원 구성에 포함.
출처: [R02 전원 입력·5V·3.3V](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/power_input.kicad_sch) · [R23 제품 사양과 전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12) · [R26 전원·회생의 외부 책임](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82)

IF-02 · 전원 → 로직/센서/통신
경로: +5V, +3V(3.3V)
계약: MAX15062 → TLV70233. 외부 보조 전류 예산은 3.3 V 50 mA, 5 V 100 mA의 보드 전체 예산으로 취급.
출처: [R02 전원 입력·5V·3.3V](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/power_input.kicad_sch) · [R23 제품 사양과 전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12)

IF-03 · MCU → DRV8323
경로: PA0/PA1/PA2 → PWM1/2/3
계약: 3x PWM, TIM 기반 30 kHz 초기 형상. 상순서와 phase_invert 처리 유지.
출처: [R03 게이트 드라이버](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/gate_driver.kicad_sch) · [R13 공통 PWM 핀](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.h#L37) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433)

IF-04 · MCU ↔ DRV8323 제어
경로: PC14 ENABLE / PC15 HIZ / PB13 nFAULT
계약: Enable과 출력 power 제어를 구분. nFAULT low 및 SPI fault status를 함께 처리.
출처: [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R19 DRV8323 enable·SPI·출력](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.cc#L77)

IF-05 · MCU ↔ DRV8323 설정
경로: PC13 MOSI / PC11 MISO / PC10 SCK / PB0 CS
계약: 원본 c1 bitbang SPI 1 MHz. OCP/CSA/deadtime 설정을 원본 순서로 전송.
출처: [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R19 DRV8323 enable·SPI·출력](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.cc#L77)

IF-06 · 센싱 → MCU
경로: PA3/ADC1, PA6/ADC2, PB1/ADC3
계약: FCUR1/2/3. 2 mΩ + gain20 + 원본 ADC 스케일/offset 교정의 조합을 보존.
출처: [R05 전류 입력 필터](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/current_sense.kicad_sch) · [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433)

IF-07 · 전압/온도 → MCU
경로: PA9/ADC5, PB12/ADC4, PA8/ADC5
계약: VBAT/FET 온도/모터 온도. ADC5는 VBAT·모터온도 번갈아 샘플. 모터온도 사용 여부는 설정.
출처: [R06 전압·온도 측정](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/vt_sense.kicad_sch) · [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433)

IF-08 · AS5047P ↔ MCU
경로: PB2 CS / PA5 CLK / PB4 MISO / PA7 MOSI
계약: onboard AUX1 SPI, 14 bit / 16384 CPR. 전기각과 출력 위치의 offset/방향/기어비는 모터 설정.
출처: [R09 온보드 엔코더](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux1.kicad_sch) · [R21 엔코더 취득·위치 처리](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/motor_position.h#L64) · [R22 온보드 엔코더 기본 모드](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/aux_port.h#L65)

IF-09 · CAN Host ↔ MCU
경로: CAN_H/L/GND → TCAN1057 → PB5 RX / PB6 TX
계약: 중재 1 Mbps·데이터 5 Mbps·BRS. 원본 레지스터/진단 프로토콜; CAN1/CAN_DBG1 동일 버스.
출처: [R08 CAN 물리층](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/can.kicad_sch) · [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R24 명령 프로토콜](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/protocol/can.md#L19)

IF-10 · 보드 ↔ 모터
경로: A/B/C 3상 출력 + 자석 피드백
계약: 모터는 시스템 경계 밖. 케이블·극수·자석·부하·회생 경로를 조립 형상으로 기록.
출처: [R04 3상 하프브리지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/h_bridge.kicad_sch) · [R09 온보드 엔코더](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux1.kicad_sch) · [R26 전원·회생의 외부 책임](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82)

IF-11 · 개발 PC ↔ MCU
경로: SWD1: 1 NC / 2 NRST / 3 SWDIO / 4 GND / 5 SWCLK / 6 +3V
계약: 원본 c1 r1.2 핀 번호. 신품 MCU의 bootloader/application 준비와 복구 경로.
출처: [R07 MCU·SWD](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/stm32g4.kicad_sch) · [R29 빌드·SWD·CAN 업데이트](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/firmware.md)

IF-12 · HW 식별 → FW
경로: PB10 pull-down / PB11 floating + revision sense
계약: c1 family=2. 검출 결과가 핀맵·센싱·전류/전력 제한 분기를 결정. 커스텀 보드에서도 의도적으로 보존/검증.
출처: [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R13 공통 PWM 핀](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.h#L37)

IF-13 · 호스트 명령 → 제어
경로: mode, position[rev], velocity[rev/s], torque[Nm], timeout[s]
계약: 원본 단위와 NaN 의미 보존. 내부 전류는 A, 전기각과 기계각 변환은 MotorPosition/FOC 원본 처리.
출처: [R20 CAN 레지스터와 AUX 연결](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_controller.cc#L370) · [R25 위치·속도·토크 명령 의미](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/control-modes.md#L5)

IF-14 · FW ↔ Flash/진단
경로: PersistentConfig·telemetry·diagnostic tunnel
계약: load/save와 설정 덤프, mode/fault/전압/온도 보고. 명령 처리와 고속 ISR 사이의 데이터 handoff는 원본 유지.
출처: [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R20 CAN 레지스터와 AUX 연결](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_controller.cc#L370) · [R28 설정·타임아웃](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/configuration.md#L290)


## 요구사항 할당표

관계 방향: `SYS-REQ → allocated_to → SYS-ARC`. 할당은 설계 책임의 연결이며 검증 통과 결과가 아니다.

| 요구사항 | 제목 | 담당 시스템 요소 |
|---|---|---|
| SYS-REQ-001 | 3상 모터 1축 구동 | SYS-ARC-002, SYS-ARC-005, SYS-ARC-006 |
| SYS-REQ-002 | DC 입력 동작 범위 | SYS-ARC-001, SYS-ARC-003, SYS-ARC-008 |
| SYS-REQ-003 | 연속 상전류 정격 | SYS-ARC-002, SYS-ARC-003, SYS-ARC-008, SYS-ARC-010 |
| SYS-REQ-004 | 피크 상전류 한계 | SYS-ARC-002, SYS-ARC-003, SYS-ARC-008 |
| SYS-REQ-005 | 정격 초과 출력 제한 | SYS-ARC-006, SYS-ARC-008 |
| SYS-REQ-006 | 상전류 측정 | SYS-ARC-003, SYS-ARC-005 |
| SYS-REQ-007 | 회전자 위치 피드백 | SYS-ARC-004, SYS-ARC-005 |
| SYS-REQ-008 | 각도 기준점 캘리브레이션 | SYS-ARC-004, SYS-ARC-009 |
| SYS-REQ-009 | 전류 제어 모드 | SYS-ARC-003, SYS-ARC-006 |
| SYS-REQ-010 | 속도 제어 모드 | SYS-ARC-004, SYS-ARC-006 |
| SYS-REQ-011 | 위치 제어 모드 | SYS-ARC-004, SYS-ARC-006 |
| SYS-REQ-012 | 제어 모드 전환 | SYS-ARC-006, SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-013 | 구동 Enable 조건 | SYS-ARC-002, SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-014 | 구동 Disable 동작 | SYS-ARC-002, SYS-ARC-006, SYS-ARC-008 |
| SYS-REQ-015 | 초기화 시 출력 억제 | SYS-ARC-001, SYS-ARC-002, SYS-ARC-005, SYS-ARC-008 |
| SYS-REQ-016 | 센서 피드백 이상 처리 | SYS-ARC-004, SYS-ARC-006, SYS-ARC-008 |
| SYS-REQ-017 | 독립적인 과전류 차단 경로 | SYS-ARC-002, SYS-ARC-003, SYS-ARC-008 |
| SYS-REQ-018 | DC 저전압 진단 | SYS-ARC-001, SYS-ARC-003, SYS-ARC-008 |
| SYS-REQ-019 | DC 과전압 진단 | SYS-ARC-001, SYS-ARC-003, SYS-ARC-008 |
| SYS-REQ-020 | 열 보호 | SYS-ARC-003, SYS-ARC-008, SYS-ARC-010 |
| SYS-REQ-021 | 구동 Enable 후 최초 명령 미수신 감지 | SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-022 | 잘못된 명령 거부 | SYS-ARC-006, SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-023 | 고장 후 재구동 방지 | SYS-ARC-002, SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-024 | Fault 코드 보고 | SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-025 | CAN FD 물리 통신 | SYS-ARC-005, SYS-ARC-007, SYS-ARC-010 |
| SYS-REQ-026 | 명령 인터페이스 | SYS-ARC-006, SYS-ARC-007 |
| SYS-REQ-027 | 상태 텔레메트리 | SYS-ARC-003, SYS-ARC-004, SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-028 | CAN FD 통신 설정 | SYS-ARC-005, SYS-ARC-007 |
| SYS-REQ-029 | 노드 주소 지정 | SYS-ARC-007, SYS-ARC-009 |
| SYS-REQ-030 | 설정값 변경 인터페이스 | SYS-ARC-007, SYS-ARC-009 |
| SYS-REQ-031 | 설정값 저장/검증 | SYS-ARC-008, SYS-ARC-009 |
| SYS-REQ-032 | 디버그·프로그래밍 연결 | SYS-ARC-005, SYS-ARC-009, SYS-ARC-010 |
| SYS-REQ-033 | 전원·신호 관측 접근성 | SYS-ARC-003, SYS-ARC-005, SYS-ARC-009, SYS-ARC-010 |
| SYS-REQ-034 | 구동 상태 보고 | SYS-ARC-005, SYS-ARC-007, SYS-ARC-008 |
| SYS-REQ-035 | 회생 에너지 상황 처리 | SYS-ARC-001, SYS-ARC-002, SYS-ARC-006, SYS-ARC-008 |
| SYS-REQ-036 | FOC/전류제어 실행주기 | SYS-ARC-005, SYS-ARC-006 |
| SYS-REQ-037 | PWM 스위칭 주파수 | SYS-ARC-002, SYS-ARC-005 |
| SYS-REQ-038 | 전류 제어 응답 성능 | SYS-ARC-003, SYS-ARC-004, SYS-ARC-006 |
| SYS-REQ-039 | 속도 제어 응답 성능 | SYS-ARC-004, SYS-ARC-006 |
| SYS-REQ-040 | 위치 제어 응답 성능 | SYS-ARC-004, SYS-ARC-006 |
| SYS-REQ-041 | 주위 온도 동작 범위 | SYS-ARC-001, SYS-ARC-002, SYS-ARC-003, SYS-ARC-010 |
| SYS-REQ-042 | 물리적 장착/연결 | SYS-ARC-001, SYS-ARC-004, SYS-ARC-007, SYS-ARC-009, SYS-ARC-010 |
| SYS-REQ-043 | 초기 구동 준비시간 | SYS-ARC-001, SYS-ARC-005, SYS-ARC-009 |
| SYS-REQ-044 | 정의된 Fault 중 PWM 출력 비활성 | SYS-ARC-002, SYS-ARC-005, SYS-ARC-008 |
| SYS-REQ-045 | 사용자 설정 과도 명령 제한 | SYS-ARC-006, SYS-ARC-008 |
| SYS-REQ-046 | 운전 중 명령 갱신 중단 감지 | SYS-ARC-006, SYS-ARC-007, SYS-ARC-008 |


# 아키텍처 분석·설계 결정·커스텀 영향

분석 방법: 고정된 원본 HW/FW와 공개 문서의 구조·설정값을 대조하고 현재 SYS.2 46건의 할당과 동작 차이를 검토했다. 본 기록은 소스 검토 결과이며 자체 보드의 시험 성적이 아니다.

채택 결정:
- 원본 플랫폼의 재사용으로 전원·센싱·게이트·FOC·프로토콜을 한 번에 맞춘다. 첫 구동에 필요한 신규 알고리즘 구현과 프로토콜 개발을 줄인다.
- HW family2 및 핀/스케일/드라이버 설정을 한 묶음으로 유지한다. 장식적 커넥터 변경도 핀 의미·접지·정격이 달라지면 HSI 변경으로 기록한다.
- 최초 제어 형상은30/30 kHz와 원본 CAN이다. 주기·RTOS·센싱 topology 변경은 첫 정상 구동 이후의 독립 변경으로 다룬다.
- 정상 제어용 호스트 명령은 원본 position-mode 경로로 통일해 timeout 동작을 재사용한다. raw mode는 검증용이다.

SYS.2/원본 차이와 실제 처리 작업:

GAP-01 · SYS-REQ-002/018/019
관찰: HW 최소10 V/절대최대51 V와 FW 기본 max_voltage54 V·저전압 fault4 V는 서로 다른 값이다.
처리: c1 제품 입력 한계로 정상운전 범위를 관리한다. 24 V 첫 구동을 먼저 수행하고 전압 범위 확대 전 실제 설정의 OV/UV 경계를 정한다. 54 V를 보드 정격으로 승계하지 않는다.

GAP-02 · SYS-REQ-003/004/041
관찰: 현재 SYS.2는5 A RMS/−40~85°C/30분 및15 A·100 ms를 사용한다. 원본 제품의5/14/20 A는 동일 조건·RMS/시간 보증으로 확인되지 않았다.
처리: 원본 성능 목표를 채택하되 기존15 A/100 ms는 임시 운전 제한으로 보존한다.20 A 목표와 연속/열 정의를 구체화할 때 SYS.2 개정. 원본 peak 값으로 지속시간을 새로 만들어 넣지 않는다.

GAP-03 · SYS-REQ-014/044
관찰: 기존 Disable 판정1 ms와 원본 stopped/fault cooldown256사이클이 불일치한다.
처리: 원본 동작으로 첫 구동 후 실제 파형을 측정한다. 즉시 HiZ가 필요한 경우 stop/fault handler를 커스텀하고 별도 시험. 본 SYS.3은1 ms 충족을 주장하지 않는다.

GAP-04 · SYS-REQ-021/046
관찰: 원본 timeout0.1 s/mode12는 영속도 제어이며 모든 raw mode에 공통 적용되지 않는다.
처리: 초기 운전은 position-mode 경로를 사용한다. 필요 시 timeout_mode0 또는 추가 watchdog을 커스텀한다. 단순 통신 중단=즉시PWM off라는 기존 해석을 SYS.2에서 정렬한다.

GAP-05 · SYS-REQ-013/021/023
관찰: 원본은 별도 arm/Enable-only 프로토콜 대신 non-stopped mode 명령으로 활성화한다.
처리: 최초 명령이 활성화를 겸하는 원본 흐름 채택. 독립 arm과 최초 명령 대기를 원하면 명령 계층에 추가하는 커스텀으로 식별한다.

GAP-06 · SYS-REQ-036/037/038~040/043
관찰: 주기30 kHz는 원본 기본값이지만 jitter·WCET·오차·정착시간·부팅시간의 제품별 수치는 확인되지 않았다.
처리: 주기는30/30 kHz로 채택한다. 나머지는 실제 모터·부하·동일 FW에서 계측해 SYS.2 판정 기준을 구체화한다.

GAP-07 · SYS-REQ-020/031
관찰: 원본 c1 FET fault_temperature75°C·margin25°C와 제품 환경−40~85°C는 다른 개념이다. 설정 저장 기능만으로 모든 손상값 거부도 입증되지 않는다.
처리: 센서온도와 주변온도/부하를 구분한다. Flash 유효성·센서 이상 시험을 Bring-up 검증에 포함한다.

특별 관리 특성(초안; 제조 공차와 시험 한계는 HWE 설계에서 구체화):
- SC-01 전원 과도·회생: 51 V 절대최대 및 설정 OV 경계를 함께 관리. 입력 TVS·커패시터·전원 흡수 경로 변경 시 영향 확인.
- SC-02 전류 스케일 조합: 2 mΩ 션트·CSA gain20·ADC offset/스케일·샘플링 창을 함께 변경 관리.
- SC-03 게이트 루프와 열: MOSFET·DRV 설정·전력 동박·적층·방열 변경 시 원본 전류 성능 재확인.
- SC-04 PWM/ADC/클럭: 170 MHz·PWM30 kHz·제어30 kHz·LPTIM1/ADC·PendSV 순서 유지.
- SC-05 HW 식별: family2 strap과 revision 감지, PWM/ADC/SPI/CAN 핀맵의 일치 여부 확인.
- SC-06 각도·상순서·자석: AS5047P 중심/공극·모터극수·방향·phase mapping·offset을 조립 형상과 묶어 관리.

출처: [R11 c1 리비전 이력](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/DESIGN.md) · [R12 보드 family 판별·핀·전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) · [R15 제어 설정과 모드](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_structs.h#L497) · [R16 PWM/ADC/ISR·전류 offset](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433) · [R17 제어율·모드 전환·보호·정지](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_control.h#L134) · [R18 DRV8323 설정 기본값](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.h#L224) · [R23 제품 사양과 전력 제한](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12) · [R26 전원·회생의 외부 책임](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82) · [R28 설정·타임아웃](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/configuration.md#L290)

# 빠른 구현 순서와 SYS.3 검토 기록

1. 원본 재현 형상 준비: 8f747f4ac448d117c1390b77ca2d80c27e751a56의 c1 r1.2 HW와 FW를 작업 기준으로 고정하고 upstream 수정분을 구분한다. 소스/설계 재사용 시 원본 Apache-2.0 고지 및 수정 이력을 함께 보관한다.
2. 로컬 hw/foc_driver_dev의 전원부 작업에서 나머지 c1 블록(게이트·3상·전류/온도/전압·MCU·CAN·AS5047P)으로 확장한다. 먼저 원본 연결을 맞춘 뒤 필요한 커넥터/테스트패드 변경을 표시한다.
3. 회로/PCB/BOM 대조: 핀맵·부품값·family strap·전류 스케일·게이트/전력 루프·자석 중심을 확인하고 제조 전 ERC/DRC와 부품 수급을 확인한다.
4. 모터 분리 Bring-up: 제한전류 24 V 전원에서5 V/3.3 V, MCU/SWD, family=2, DRV SPI/nFAULT, PWM/HiZ를 확인한다. 이 단계에서 불명확한 입력 한계 전체를 sweep하지 않는다.
5. 원본 bootloader/application으로 CAN1M/5M 접속, mode/fault·전압/온도·설정 load/save와 원본 client/tool 경로를 확인한다. 실제 빌드/flash 결과와 SHA를 남긴다.
6. 실제 모터·자석 장착 후 moteus_tool 캘리브레이션 및 저전류 구동. position-mode 기반 토크→속도→위치 명령을 확인하고 초기 설정 덤프를 저장한다.
7. 30 kHz ISR 완료시간/지터, stop/timeout/fault 출력, 전류/열/전력 제한을 계측한다. 여기서 원본과 SYS.2 차이를 확정하고 필요한 커스텀만 적용한다.

이번 SYS.3 초안의 검토 범위:
- 10개 시스템 요소와 외부 시스템 경계를 정의했다.
- 14개 인터페이스와 원본 핀·단위·기본 주기를 기록했다.
- 초기화/교정/구동/stop/fault/timeout/회생 시나리오를 기록했다.
- 기존 SYS-REQ-001~046 모두를 하나 이상의 시스템 요소에 할당했다.
- 참조 소스별 immutable URL/SHA256을 reference_manifest.json에 기록했다.
- SYS.2의 미결정 사항·NotAssessed 및 기존 상태를 임의로 Approved로 바꾸지 않았다.

검토 결과: ID·링크 무결성, 46/46 요구사항 할당, 고정 소스 30개 SHA256 및 ALM SQLite 반영 확인 완료. 설계 검토 승인, 제조 가능성 확정, HW/FW 빌드 성공, HWE/SWE/SYS 검증 PASS는 아직 수행하지 않았다. 사용자 개발 방향은2026-10-31 지시를 반영했으며 아키텍처 Draft 0.1로 다음 실제 개발에 사용할 수 있다.

다음 단계 산출물은 이 요소/인터페이스를 입력으로 한 HWE.1/SWE.1의 세부 요구와 HWE.2의 원본 대비 회로/PCB 차이 목록이다. 전체 프로세스 문서를 끝낼 때까지 개발을 기다리지 않고 위 순서의 단계마다 필요한 기록만 갱신한다.

출처: [R01 c1 회로·PCB](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/moteus_c1.kicad_pcb) · [R14 초기화·CAN 설정·메인 루프](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) · [R20 CAN 레지스터와 AUX 연결](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_controller.cc#L370) · [R25 위치·속도·토크 명령 의미](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/control-modes.md#L5) · [R29 빌드·SWD·CAN 업데이트](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/firmware.md) · [R30 저장소 라이선스](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/LICENSE)

## 참조 자료 목록

| ID | 확인 자료 | 고정 파일 |
|---|---|---|
| R01 | c1 회로·PCB | [hw/c1/r1.2/moteus_c1.kicad_pcb](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/moteus_c1.kicad_pcb) |
| R02 | 전원 입력·5V·3.3V | [hw/c1/r1.2/power_input.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/power_input.kicad_sch) |
| R03 | 게이트 드라이버 | [hw/c1/r1.2/gate_driver.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/gate_driver.kicad_sch) |
| R04 | 3상 하프브리지 | [hw/c1/r1.2/h_bridge.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/h_bridge.kicad_sch) |
| R05 | 전류 입력 필터 | [hw/c1/r1.2/current_sense.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/current_sense.kicad_sch) |
| R06 | 전압·온도 측정 | [hw/c1/r1.2/vt_sense.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/vt_sense.kicad_sch) |
| R07 | MCU·SWD | [hw/c1/r1.2/stm32g4.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/stm32g4.kicad_sch) |
| R08 | CAN 물리층 | [hw/c1/r1.2/can.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/can.kicad_sch) |
| R09 | 온보드 엔코더 | [hw/c1/r1.2/aux1.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux1.kicad_sch) |
| R10 | 외부 센서 AUX2 | [hw/c1/r1.2/aux2.kicad_sch](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/r1.2/aux2.kicad_sch) |
| R11 | c1 리비전 이력 | [hw/c1/DESIGN.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/hw/c1/DESIGN.md) |
| R12 | 보드 family 판별·핀·전력 제한 | [fw/moteus_hw.cc](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.cc#L365) |
| R13 | 공통 PWM 핀 | [fw/moteus_hw.h](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_hw.h#L37) |
| R14 | 초기화·CAN 설정·메인 루프 | [fw/moteus.cc](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus.cc#L155) |
| R15 | 제어 설정과 모드 | [fw/bldc_servo_structs.h](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_structs.h#L497) |
| R16 | PWM/ADC/ISR·전류 offset | [fw/bldc_servo.cc](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo.cc#L433) |
| R17 | 제어율·모드 전환·보호·정지 | [fw/bldc_servo_control.h](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/bldc_servo_control.h#L134) |
| R18 | DRV8323 설정 기본값 | [fw/drv8323.h](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.h#L224) |
| R19 | DRV8323 enable·SPI·출력 | [fw/drv8323.cc](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/drv8323.cc#L77) |
| R20 | CAN 레지스터와 AUX 연결 | [fw/moteus_controller.cc](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/moteus_controller.cc#L370) |
| R21 | 엔코더 취득·위치 처리 | [fw/motor_position.h](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/motor_position.h#L64) |
| R22 | 온보드 엔코더 기본 모드 | [fw/aux_port.h](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/fw/aux_port.h#L65) |
| R23 | 제품 사양과 전력 제한 | [docs/reference/hardware.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/hardware.md#L12) |
| R24 | 명령 프로토콜 | [docs/protocol/can.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/protocol/can.md#L19) |
| R25 | 위치·속도·토크 명령 의미 | [docs/guides/control-modes.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/control-modes.md#L5) |
| R26 | 전원·회생의 외부 책임 | [docs/guides/electrical-setup.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/guides/electrical-setup.md#L82) |
| R27 | 제어 구조 설명 | [docs/reference/theory.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/theory.md) |
| R28 | 설정·타임아웃 | [docs/reference/configuration.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/configuration.md#L290) |
| R29 | 빌드·SWD·CAN 업데이트 | [docs/reference/firmware.md](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/docs/reference/firmware.md) |
| R30 | 저장소 라이선스 | [LICENSE](https://github.com/mjbots/moteus/blob/8f747f4ac448d117c1390b77ca2d80c27e751a56/LICENSE) |

