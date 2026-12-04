// Intercom on a Xiaomi LYWSD03MMC running ZigbeeTLc, "domofon" headless build (no LCD, no T&H sensor).
// occupancy = ring (P8 active for at least 0.6 s). state ON = open sequence: hook up (P9) -> wait for
// answer -> key (P7) -> hook down. The device turns itself back OFF when the sequence ends.
// opened_by_code = the short beep the PC255 plays when the door is opened with this flat's entry
// code (firmware 20073001 and later). It turns on ~3 s after the beep and off 3 s later. The firmware
// sends it straight to the coordinator, so it needs no binding or reporting setup.
// No temperature reports in this build, so battery reports every <=5 min are the "alive" signal.
import * as m from 'zigbee-herdsman-converters/lib/modernExtend';

export default {
    zigbeeModel: ['DOMOFON-z'],
    model: 'DOMOFON-z',
    vendor: 'DIY',
    description: 'Domofon (LYWSD03MMC + ZigbeeTLc, bez wyświetlacza)',
    extend: [
        m.occupancy(),
        m.onOff({powerOnBehavior: false}),
        m.battery({voltage: true, percentageReportingConfig: {min: 10, max: 300, change: 10}}),
        m.binary({
            name: 'opened_by_code',
            cluster: 'genBinaryInput',
            attribute: 'presentValue',
            valueOn: [true, 1],
            valueOff: [false, 0],
            description: 'Drzwi otwarte kodem mieszkania (krótki pisk na wejściu dzwonka)',
            reporting: false,
            access: 'STATE',
        }),
    ],
    ota: true,
};
