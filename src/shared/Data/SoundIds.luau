--!strict
-- the uploaded file of every bank, 0 until it is uploaded: a bank without an id is silent
-- the files are art/out/sfx/fae_sfx_<bank>.flac, where each sound lies in them is in SoundBanks
return {
	banks = {
		combat = 138702151219701,
		swings = 0,
		races = 0,
		enemies = 0,
		movement = 0,
		ui = 0,
	} :: { [string]: number },
	-- the catalogue sounds from before, played as long as the bank of a cue is missing
	stand = {
		whoosh = 7118966167,
		impact = 128314503038887,
		chime = 8454586330,
	} :: { [string]: number },
}
