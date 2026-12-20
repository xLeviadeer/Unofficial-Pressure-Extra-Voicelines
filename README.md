# Unofficial Pressure Extra Voicelines
*Unofficial Pressure Extra Voicelines* is a companion app that adds unofficial extra voicelines to [Roblox Pressure](https://www.roblox.com/games/12411473842/Pressure) when certain events occur. This project is not endorsed by [Pressure](https://www.roblox.com/games/12411473842/Pressure) or [Urbanshade Hadal](https://www.roblox.com/communities/9683893/Urbanshade-Hadal-Division#!/about) division. It is soley developed by [xLeviadeer](https://github.com/xLeviadeer), an external party. 

In *Unofficial Pressure Extra Voicelines* you can experience 8 different characters by multiple voice actors. Over 330+ unique voicelines are included. 

https://github.com/user-attachments/assets/4ff97948-9156-4da5-a304-89edfc573a67

The showcase video is highly compressed because of Github restrictions. Enable sound to hear voices. You may also view a full quality version of the showcase video [here](https://youtu.be/3xbcAtsYV5A).

How do I Use it?
--- 
1. **Download** the program from the [releases](../../releases) page and run the `PEV.exe` file to open the program
2. **Enable** any **modes** & **voices** you'd like 
3. **Open Pressure** and start playing
    * you should hear a message welcoming you when you open the game. If not, try using the “manual wipe” button and then re-open Pressure
  
A Roblox volume of "3" or (bars) or similar is recommended to match the volume of the program. You can adjust your volume in the Roblox settings. 

How does it work? Is it dangerous?
---
This program works by checking for the existence of files in the Roblox's data. ¡**It does not interact—whatsoever—with the Roblox executable¡** and ¡**it does not inject any data to Roblox or otherwise touch any memory associated with Roblox**¡. ¡**The program does not send any network requests or connect to the internet, including not networking with Roblox whatsoever**¡. There are two mechanisms which this program is capable of obtaining data using: ⸉identifying⸉ via checking if a file exists, and ⸉deleting⸉ deleting a file. Additionally, the program reads Roblox's `log` files to check when rooms have been generated (thanks to the developments made in [Franktorio's Approach](https://github.com/frankmromo/franktorio-pressure-scanner)). Outside of these operations the program ¡**never**¡ interacts with Roblox as a system. This is the mechanism that is used to trigger voicelines. 

This system is comparable to systems like [Corestrap](https://github.com/selvoxel/corestrap) which work with the static data that Roblox uses before launching. However, the operations this program performs are even less involved than Corestrap. Corestrap modifies files (asset replacement), which this program does not. 

Because this source of data is flakey, expect the program to sometimes malfunction. The program needs to track complex inferred states like whether the player is currently within a match. But it can only determine that by using indirect contextual information. This method is used to ensure the saftey of this program, but creates a compromise to accuracy.

This program—fundamentally—cannot affect your gameplay directly, because it has no connection to Roblox itself. It is a cosmetic companion app designed for entertainment. 

What is added?
---
### Sound Modes
Modes are optional voiceline features you can enable or disable at any time during gameplay as long as the program has been open since joining the game ¡before entering a match¡.
* **Rickety Splickety Mode**
    * Rickety splickety mode allows the fan-made angler "Rabba-Rabba" to attempt to scare you during gameplay. Rabba-Rabba sounds very similar to how Anglers in the base game sound. Rabba-Rabba cannot kill you.
* **Green Friend Mode**
    * Green friend mode adds voicelines for "Green Friend" which play at a random intervals during gameplay. 

### Custom Voicelines
Voicelines can occur during all of the following scenarios
* angler appearing
    <!-- * at the moment, the current pressure update contains causes an issue with angler detection ╎ expect to hear an error message about 1 to 2 minutes in. for the time, angler detection still works as intended in Legacy WTW P1 mode.  -->
* pinkie appearing
* joining the Pressure lobby
* starting a game in Pressure normal mode
* eyefestation appearing or being enraged
* a mid-game grand encounter beginning
    * abomination
    * firewall
    * searchlights
* special areas being reached
    * oxygen gardens
    * the dredge
    * navi's room
* the crystal being grabbed
* a orb being created by a ghost
* the player dying

Characters & Credits
---
The addon has several "characters" with different voices that talk to you over the course of gameplay.
* **Nessa**: voiced by [Charybdis](https://www.castingcall.club/m/charybdis19)
* **Luc**: voiced by [Joshua McDonagh](https://www.castingcall.club/m/joshua-mcdonagh)
* **Ezra**: voiced by [Kamilla Brunet](https://www.castingcall.club/m/lllprincess)
* **Dundre**: voiced by [Zigmas](https://www.castingcall.club/m/burn-the-night)
* **Green Imaginary Friend**: voiced by [xLeviadeer](https://github.com/xLeviadeer)
* **Rabba Rabba**: voiced by [xLeviadeer](https://github.com/xLeviadeer)
* **Mayer**: voiced by anonymous
* **NoobCrusher**: voiced by anonymous

System messages are voiced by Charybdis and Joshua McDonagh.

Voiceline audio files for non-joke characters are not included in the public repository contents. This is done to protect voices from being used in AI training. Download and run the program from the [releases](../../releases) page to experience non-joke voicelines, or provide voiceline files manually under `assets/sounds`.

Supporting this Project
--- 
Supporting this project helps to cover development costs including the programming and voice acting expenses. If you'd like to support the project, voluntary donations help offset these expenses. Every contribution is greatly appreciated, but never expected. Thank you for helping make this project possible!

You can support this project [here](https://www.paypal.com/donate/?business=ZHLZM6XAGPKMS&no_recurring=0&item_name=Supporting+me+helps+to+enable+me+to+continue+development+and+making+improvements+to+my+projects.+Any+support+is+appreciated.+&currency_code=USD).
