from abc import ABC, abstractmethod

class MediaFile(ABC):
    @abstractmethod
    def play(self):
        pass

class MP3File(MediaFile):
    def play(self):
        print('Воспроизведение MP3 файла')

class MP4File(MediaFile):
    def play(self):
        print('Воспроизведение MP4 файла')

class WAVFile(MediaFile):
    def play(self):
        print('Воспроизведение WAV файла')

files = [MP3File(), MP4File(), WAVFile()]
for file in files:
    file.play()