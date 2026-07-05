**DESIGN AND DEVELOPMENT OF RUGGED LAPTOP** BITS ZG628T: Dissertation 

by 

**(Insert Student Name)**   
**(Insert Student ID Number)** 

Dissertation work carried out at 

**(Insert Organization Name, Location Name)** 

Submitted in partial fulfilment of **(Insert Programme Name)** degree programme 

Under the Supervision of 

**(Insert Supervisor Name)** 

**(Insert Organization Name, Location Name)** 

**![][image1]**  
**BIRLA INSTITUTE OF TECHNOLOGY & SCIENCE** 

**PILANI (RAJASTHAN)** 

**(Insert Month and Year)**

1   
**DESIGN AND DEVELOPMENT OF RUGGED LAPTOP** BITS ZG628T: Dissertation 

by 

**(Insert Student Name)** 

**(Insert Student ID Number)** 

Dissertation work carried out at 

**(Insert Organization Name, Location Name)** 

Submitted in partial fulfilment of **(Insert Programme Name)** degree programme 

Under the Supervision of 

**(Insert Supervisor Name)** 

**(Insert Organization Name, Location Name)** 

**![][image2]**  
**BIRLA INSTITUTE OF TECHNOLOGY & SCIENCE** 

**PILANI (RAJASTHAN)** 

**(Insert Month and Year)**

2   
**ABSTRACT** 

Rugged laptop is a personal computer for mobile use, which can be used as computing  subsystem in any project. This is a Computing Platform based on Intel core i7 processor with 15” Display featuring rich I/O expansion for connecting communication devices. 

Rugged laptop mainly consists of COM Express module, Carrier card, Interfaces PCBs, 15”display with touch screen, speaker, keyboard and Touchpad. External interfaces can be configured. Storage memory, RAM and battery configurations are also available based on the requirements. Processor module up gradation to higher version of COMEX module (Basic or Compact) caters easy up gradation of the system 

ComEx (Computer on module Express) Module is a major component in the RLAP. This processor board has got Intel core i7 processor, power management circuit and all IO interfaces terminated on Type 6 ComEx standard connectors. 

COM Express, a computer-on-module (COM) form factor, is a highly integrated and compact PC that can be used in a design application much like an integrated circuit component. Each COM Express Module COM integrates core CPU and memory functionality, the common I/O of a PC, USB, audio and Ethernet. All I/O signals are mapped to two high density, low profile connectors on the bottom side of the module. The COM modules plug into a baseboard that is typically customized to the application. 

The weight of the system is not more than 6.5Kgs. The battery capacity should last for more than 8 hours. Indicators for power and battery status are available in the product. 

**Signature of the Student Signature of the Supervisor Name: Name:** 

**Date: Date:** 

**Place: Place:**

3   
Contents 

1\. MODULES IN RUGGED LAPTOP ............................................................................. 5 2\. FUNCTIONAL BLOCK DIAGRAM/DESCRIPTION OF RUGGED LAPTOP ............... 8 3\. MAJOR TECHNICAL SPECIFICATIONS OF RLAP................................................... 9 4\. DESIGN CONSIDERATIONS ...................................................................................10 5\. FUTURE PLAN.........................................................................................................10 

Figure 1: MODULES IN RUGGED LAPTOP ......................................................................... 5 Figure 2: FUNCTIONAL BLOCK DIAGRAM.......................................................................... 8 

Table 1: TECHNICAL SPECIFICATIONS OF RLAP ............................................................10

4   
**1\. MODULES IN RUGGED LAPTOP**   
The main modules in RLAP are namely Com Express with 8 GB RAM, Real Time Clock, SATA storage, I/O interfaces, Display with touchscreen. All the modules are represented in Figure 1 below. 

**SYSTEM / SUB SYSTEM DESCRIPTION:** RLAP system consists of following major components namely 

(a) ComEx Module with RAM 

(b) SATA Storage 

(c) RTC battery (Bat1) and Power Button 

(d) Keyboard 

(e) LCD Display and Touch screen 

(f) DVD Drive 

(g) Battery IF Card and Battery 

(h) IO IF card 

(i) Speakers and Audio Jacks 

The description of each of the major components is explained below:

5   
a) **Comex Module with RAM** : ComEx (Computer on module Express) Module is a processor board which has got Intel core i7 processor, power management circuit and all IO interfaces terminated on Type 6 ComEx standard connectors. 

This module has got two DDR4 SODIMM RAM slots for memory interface on which 8 GB RAM is loaded on one slot. The module supports up to 32GB expandable memory including both slots. 

b) **Comex Carrier**: ComEx **(**Computer on module Express) Carrier card interfaces to ComEx module via Type 6 standard connectors for all IO interfaces and power supply. 

All power supplies required for ComEx module are generated on Carrier board and IO interfaces are converted to suitable voltage levels required for userinterface.  Power management and Battery charger controller are available on thiscard works  based on the configuration of BIOS on ComEx module. 

PCIe based module, USB based module and SATA based module interfaces are terminated on this card on various connectors to connect respective modules. 

c) **SATA Storage**: SATA storage device is a Solid State Device of 512 GB **storage** memory and it interfaces with SATA II/III of ComEx carrier. OS and local backup are stored in this device. 

d) **RTC Battery and Power Button**: RTC CMOS battery is used for Real Time Clock (RTC) to keep the system date and time running during system off condition.  This is not a rechargeable battery and it should be replaced if the system date and time are not matching with real time. 

Power button is a momentary push button which is used to Switch ON the RLAP by pressing once and force shut down of RLAP also can be performed bypressing and holding for 4 Seconds. 

e) **Keyboard**: RLAP has got fully sealed standard QWERTY Keyboard for its input operations. Keyboard supports Backlight for night time operations. 

f) **LCD Display:** LCD display is the major component of RLAP which displays output display functionalities and the system running status for user interface.

6   
This 15 inch (diagonally) supports 1600 x 1200 resolution and brightness control feature. Display is protected by toughened glass to avoid scratches and display damage due to harsh environmental conditions. This glass type material has anti glare feature. 

g) **DVD Drive:** DVD drive is a Multimedia interface with SATA II/III with ComEx carrier  and it supports CD/DVD ± R/W modes. It supports single layer, Double layer DVDs;  manual and soft eject. 

h) **Battery If Card and Battery**: Battery interface card used to connect smart Rechargeable 14.4V Li-ion battery for system backup. Battery will be charged via Battery charger controller available on ComEx carrier card through SMBus interface. 

i) **IO IF Card:** IO interface card interfaces to ComEx carrier card via high speed connector with all External IO interfaces including DC power supply. All IO interfaces are terminated externally through standard connector with EMI filters and ESD protection. 

j) **Speakers and Audio Jacks:** Two Built-in speakers interfaces to ComEx carrier card for Speaker out interface. Speakers supports stereo output with left and right speakers. 

k) Two Audio Jacks are standard 3.5mm connectors for headphones and MIC. Audio jack supports stereo output and jack detect feature.

7   
**2\. FUNCTIONAL BLOCK DIAGRAM/DESCRIPTION OF RUGGED LAPTOP** 

The battery B1 and B2 are connected through a SM Bus (System Management Bus). The SM Bus is a single ended simple two-wire bus for the communication to the power source to the motherboard for ON/OFF instructions. The 12V supply is provided to  IC3790. 5V is the standby voltage. With 12V the Com Express module will be powered  ON. The power management block is required for monitoring power connections and  battery charges, charging of batteries when necessary, regulating the real-time clock  in RLAP. The functional block diagram of RLAP is shown below inFigure 2\. 

The Com Express module connects all the interfaces, audio codec for speaker, LVDS display, SATA storage and SATA DVD. 

**1\. INTERFACES** 

a) USB interface: designed to standardize the connection of peripherals. Examples of peripherals that can be connected via USB include computer keyboard, mice, video cameras, printers, portable media players, disk drives. 

b) **Ethernet interface:** networking interface which allows the computer to connect to Local Area Network(LAN)

8   
c) **Serial interface:** a communication interface that transmits data as a single stream of bits. Can be used for communication between two Laptops. 

d) **VGA interface:** An interface between RLAP and other monitor. It can used for Interface for video output, extended display and as monitor with higher resolution. 

**2\. AUDIO CODEC** 

Audio codec is capable of encoding or decoding a digital data stream (a codec) that encodes or decodes audio. 

**3\. RS232 TRANCEIVER** 

Is a serial communication used for transmission of data . The choice of MAX 3243 has the capability of auto-power-down is used to automatically save power when the receivers are unconnected. 

**4\. RTC BATTERY** 

The RTC battery provides power for the internal clock/calendar and for maintaining system configuration settings. 

**3\. MAJOR TECHNICAL SPECIFICATIONS OF RLAP**

| SL no  | Technical parameter |  |
| ----- | :---- | ----- |
| 1\.  | Processor used  | Intel core i7Gen |
| 2\.  | Processor Frequency  | 2.6GHz, Max. Turbo 3.4GHz |
| 3\.  | Cache  | 4MB smart cache. Smart Cache shares the actual cache memory between the cores of a multi-core processor. |
| 4\.  | Memory  | 8GB DDR4 expandable upto 16GB |
| 5\.  | Storage  | 512GB mSATA SSD |
| 6\.  | Graphics  | Intel HD Graphics 520 |
| 7\.  | Keyboard  | Fully sealed QWERTY with Backlight |
| 8\.  | Display  | 15” TFT LCD display, Sun-readable, 1600x1200 Pixels |
| 9\.  | DVD Drive  | Integrated SATA DVD RW |
| 10\.  | LAN  | 3- Giga bit Ethernet circular connector |
| 11\.  | Serial Port  | 3- standard serial circular connector |
| 12\.  | External Display  | 1- standard VGA circular connector, 1 Display |

9 

|  |  | port |
| ----- | :---- | :---- |
| 13\.  | USB  | 3- USB 2.0 port circular connector  2- USB 3.0 Port circular connector |
| 14\.  | Audio  | 1- Audio IN, 1- Audio OUT Port and 2- Built in speakers |
| 15\.  | Battery  | Dual Li-ion, 14.4V, 6.8Ah Rechargeable |
| 16\.  | Power  | 1-Power IN circular Connector, Nominal 18 to 28V DC Input with External AC-DC adapter |
| 17\.  | OS  | WIN 10 64bit/ RHEL 7.x |
| 18\.  | Dimensions  | 370±5.0 x 323±5.0 x 76±5.0 mm |
| 19\.  | Environmental  | JSS 55555- Class L2J/L3 |
| 20\.  | Weight  | ≤ 5.1 Kg |
| 21\.  | Cable assemblies  | Ethernet, USB TYP 1, USB TYP 2, VGA, Serial, AC-DC adapter |

Table 1: TECHNICAL SPECIFICATIONS OF RLAP 

**4\. DESIGN CONSIDERATIONS:** 

∙ System supports windows, Linux Operating system 

∙ FMEA analysis 

∙ MIL STD 1472G for man portability of the product, modular design and mobile feature of the product is incorporated. 

∙ List of cables used: Display LVDS cable, power cable, DC IN power cable, speaker cable, audio jack cable, battery cable. 

**5\. FUTURE PLAN:**

| Sl  No | Phases  | Start Date – End Date  | Work to be  done | Status |
| ----- | :---- | ----- | ----- | :---- |
| 1  | Dissertation  outline | 05 Jan 2021 –  04.02.2021 | Literature review and prepare  Dissertation  outline | COMPLETED |
| 2  | Design and  Development | 05.02.2021 –  20.03.2021 | Design &  Development  Activity | COMPLETED |
| 3  | Testing  | 22.03.2021 –  | Software Testing,  | PENDING |

10 

|  |  | 06.04.2021  | User Evaluation and Conclusion |  |
| ----- | :---- | :---- | :---- | :---- |
| 4  | Dissertation  Review | 07.04.2021 –  12.04.2021 | Submit  dissertation to  supervisor &  Additional  Examiner for  review and  feedback | PENDING |
| 5  | Submission  | 13.04.2021 –  19.04.2021 | Final Review and submission of  dissertation | PENDING |

**6\. ABBREVIATIONS**

| ComEx  | Computer on module Express |
| :---- | :---- |
| CPU  | Central Processing Unit |
| DDR  | Double Data Rate |
| DVD  | Digital versatile disc |
| I/O  | Input/Output |
| IF  | Interface |
| LAN  | Local Area Network(LAN) |
| LVDS  | Low Voltage Differential Signalling |
| PC  | Personnel Computer |
| PCB  | Printed Circuit Board |
| PCIe  | peripheral component interconnect express |
| RAM  | Random Access Memory |
| RLAP  | Rugged laptop |
| RTC  | Real Time Clock |
| SATA  | Serial Advanced Technology Attachment |
| SMBus  | System Management Bus |
| USB  | Universal Serial Bus |
| VGA  | Visual Graphics Array |

11 

[image1]: <data:image/png;base64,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>

[image2]: <data:image/png;base64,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>